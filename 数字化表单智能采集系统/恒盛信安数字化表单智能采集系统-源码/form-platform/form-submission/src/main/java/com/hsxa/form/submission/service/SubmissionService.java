package com.hsxa.form.submission.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.fasterxml.jackson.databind.JsonNode;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.common.event.AiCheckRequestedEvent;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.common.util.LocalCache;
import com.hsxa.form.form.entity.FormShareLink;
import com.hsxa.form.form.entity.FormTemplate;
import com.hsxa.form.form.entity.FormVersion;
import com.hsxa.form.form.schema.FieldSchema;
import com.hsxa.form.form.schema.FormSchema;
import com.hsxa.form.form.service.FormService;
import com.hsxa.form.form.service.ShareLinkService;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.security.crypto.CryptoService;
import com.hsxa.form.security.model.CurrentUser;
import com.hsxa.form.submission.entity.FormAttachment;
import com.hsxa.form.submission.entity.FormSubmission;
import com.hsxa.form.submission.entity.FormSubmissionValue;
import com.hsxa.form.submission.mapper.FormAttachmentMapper;
import com.hsxa.form.submission.mapper.FormSubmissionMapper;
import com.hsxa.form.submission.mapper.FormSubmissionValueMapper;
import com.hsxa.form.submission.model.AttachmentRef;
import com.hsxa.form.submission.model.SubmitRequest;
import com.hsxa.form.submission.model.SubmitResultVO;
import com.hsxa.form.submission.model.UniqueRequest;
import com.hsxa.form.submission.model.UniqueVO;
import com.hsxa.form.validation.ValidationContext;
import com.hsxa.form.validation.ValidationEngine;
import com.hsxa.form.validation.model.ValidationError;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiPredicate;
import java.util.function.Function;

/**
 * 提交主流程：访问控制 → 幂等 → 版本绑定 → 服务端复核 → 竖表写入 → 附件绑定 → AI 事件。
 *
 * 这个方法长得吓人，其实是一步一步顺着下来的。我本来想拆成几个小方法，
 * 但拆完发现参数要传一大串，反而更乱，就留着了。看的时候按注释分段看就行。
 */
@Service
public class SubmissionService {

    private static final Logger log = LoggerFactory.getLogger(SubmissionService.class);
    private static final String DRAFT_PREFIX = "form:draft:";

    private final FormService formService;
    private final ShareLinkService shareLinkService;
    private final AccessControlService accessService;
    private final FormSubmissionMapper submissionMapper;
    private final FormSubmissionValueMapper valueMapper;
    private final FormAttachmentMapper attachmentMapper;
    private final CryptoService cryptoService;
    private final JdbcTemplate jdbcTemplate;
    private final ApplicationEventPublisher eventPublisher;

    public SubmissionService(FormService formService, ShareLinkService shareLinkService,
                             AccessControlService accessService, FormSubmissionMapper submissionMapper,
                             FormSubmissionValueMapper valueMapper, FormAttachmentMapper attachmentMapper,
                             CryptoService cryptoService, JdbcTemplate jdbcTemplate,
                              ApplicationEventPublisher eventPublisher) {


        this.formService = formService;
        this.shareLinkService = shareLinkService;
        this.accessService = accessService;
        this.submissionMapper = submissionMapper;
        this.valueMapper = valueMapper;
        this.attachmentMapper = attachmentMapper;
        this.cryptoService = cryptoService;
        this.jdbcTemplate = jdbcTemplate;
        this.eventPublisher = eventPublisher;
    }

    @Transactional
    public SubmitResultVO submit(String code, SubmitRequest request, String ip, String userAgent) {
        // clientToken 是幂等用的，格式必须像 UUID。这个正则其实没那么严，
        // 32 到 40 位十六进制加横杠都放过，前端那边也是这么校验的
        if (request.getClientToken() == null || !request.getClientToken().matches("[0-9a-fA-F-]{32,40}")) {
            throw new BizException(ErrorCode.PARAM_ERROR, "clientToken 必须为 UUID");
        }

        // values 给个默认空 map，省得后面到处判空
        if (request.getValues() == null) {
            request.setValues(new HashMap<>());
        }

        FormTemplate biaoDan = formService.findByCode(code);
        accessService.requireOpen(biaoDan);

        // 先把访问权限验了，密码、分享链接、登录态都在这儿处理
        com.hsxa.form.submission.service.AccessControlService.AccessResult fangWenJieGuo =
                accessService.verifyForSubmit(biaoDan, request.getShareToken(), request.getAccessPassword(),
                        request.getAccessToken(), ip);

        // 幂等优先：同一个 clientToken 直接返回上次的结果，不重复写库
        // 注意这一步在次数限制之前，不然用户重试一下就被算两次了
        SubmitResultVO yiYouJieGuo = anKeHuDuanLingPaiChaZhao(biaoDan.getId(), request.getClientToken());
        if (yiYouJieGuo != null) {
            yiYouJieGuo.setDuplicated(true);
            return yiYouJieGuo;
        }

        String tiJiaoRenBiaoShi = quTiJiaoRenBiaoShi(ip);
        accessService.checkLimits(biaoDan, tiJiaoRenBiaoShi);

        // 版本必须是最新的已发布版本，前端拿的是旧版本就让它刷新
        FormVersion banBen = formService.getPublishedVersion(biaoDan);
        if (request.getFormVersionId() != null && !request.getFormVersionId().equals(banBen.getId())) {
            throw new BizException(ErrorCode.CONFLICT, "表单版本已更新，请刷新后重试");
        }

        FormSchema jieGou = JsonUtils.fromJson(banBen.getSchemaJson(), FormSchema.class);
        if (jieGou == null) {
            throw new BizException(ErrorCode.INTERNAL_ERROR, "表单 Schema 解析失败");
        }

        // 唯一性检查和文件存在性检查都要查库，所以以回调的形式塞给校验引擎，
        // 这样校验模块自己不用依赖 mapper，模块边界干净一点
        ValidationContext yanZhengShangXiaWen = new ValidationContext(
                new BiPredicate<String, Map<String, Object>>() {
                    @Override
                    public boolean test(String ziDuanKey, Map<String, Object> ziDuanZhi) {
                        return weiYiZhiYiCunZai(biaoDan.getId(), ziDuanKey, ziDuanZhi);
                    }
                },
                new Function<Map<String, Object>, Boolean>() {
                    @Override
                    public Boolean apply(Map<String, Object> wenJian) {
                        return wenJianYiCunZai(biaoDan.getId(), wenJian);
                    }
                });

        List<ValidationError> cuoWuLieBiao =
                ValidationEngine.validate(jieGou, request.getValues(), yanZhengShangXiaWen);

        // warning 不拦提交，只把 error 挑出来。原来用 stream 写的，现在拆开
        List<ValidationError> zuDuanLieBiao = new ArrayList<>();
        for (ValidationError yiGeCuoWu : cuoWuLieBiao) {
            if (!"warning".equalsIgnoreCase(yiGeCuoWu.getSeverity())) {
                zuDuanLieBiao.add(yiGeCuoWu);
            }
        }
        if (!zuDuanLieBiao.isEmpty()) {
            // 这里把全部错误都返回，包括 warning，前端要一起展示
            throw new BizException(ErrorCode.FORM_VALIDATION_FAILED, "表单校验未通过",
                    Map.of("errors", cuoWuLieBiao));
        }

        LocalDateTime xianZai = LocalDateTime.now();
        FormSubmission tiJiaoJiLu = new FormSubmission();
        tiJiaoJiLu.setFormId(biaoDan.getId());
        tiJiaoJiLu.setFormVersionId(banBen.getId());
        tiJiaoJiLu.setSubmissionNo(com.hsxa.form.common.util.IdUtils.submissionNo(biaoDan.getCode()));

        // 主表数据是 values 加 subforms 拼起来的，子表单单独存一份在 JSON 里
        Map<String, Object> quanBuShuJu = new LinkedHashMap<>(request.getValues());
        if (request.getSubforms() != null && !request.getSubforms().isEmpty()) {
            quanBuShuJu.putAll(request.getSubforms());
        }
        tiJiaoJiLu.setDataJson(JsonUtils.toJson(quanBuShuJu));

        CurrentUser dangQianYongHu = CurrentUserHolder.getOrNull();
        if (dangQianYongHu != null) {
            tiJiaoJiLu.setSubmitterId(dangQianYongHu.getId());
            tiJiaoJiLu.setSubmitterName(dangQianYongHu.getRealName());
            tiJiaoJiLu.setSubmitterDeptId(dangQianYongHu.getDeptId());
        } else {
            // 匿名的就看看表单里有没有 reporterName 这个字段，有就拿它当提交人
            // 这个字段名是业务定的，别改成 reporter 之类的
            Object tiJiaoRen = request.getValues().get("reporterName");
            if (tiJiaoRen != null && StringUtils.hasText(String.valueOf(tiJiaoRen))) {
                tiJiaoJiLu.setSubmitterName(String.valueOf(tiJiaoRen));
            }
        }

        tiJiaoJiLu.setSubmitterIp(ip);
        tiJiaoJiLu.setUserAgent(userAgent);

        if (request.getMeta() == null) {
            tiJiaoJiLu.setDeviceId(null);
        } else {
            tiJiaoJiLu.setDeviceId(request.getMeta().getDeviceId());
        }

        tiJiaoJiLu.setChannel(panDuanQuDao(request, fangWenJieGuo));

        if (request.getMeta() == null) {
            tiJiaoJiLu.setDurationMs(null);
        } else {
            tiJiaoJiLu.setDurationMs(request.getMeta().getDurationMs());
        }

        tiJiaoJiLu.setStatus("NORMAL");

        // 表单开了 AI 检测就排队，没开就标记跳过
        if (Integer.valueOf(1).equals(biaoDan.getAiEnabled())) {
            tiJiaoJiLu.setAiStatus("PENDING");
        } else {
            tiJiaoJiLu.setAiStatus("SKIPPED");
        }

        tiJiaoJiLu.setReviewStatus("NONE");
        tiJiaoJiLu.setClientToken(request.getClientToken());

        if (request.getMeta() == null) {
            tiJiaoJiLu.setSource(null);
        } else {
            tiJiaoJiLu.setSource(request.getMeta().getSource());
        }

        tiJiaoJiLu.setCreateTime(xianZai);
        tiJiaoJiLu.setUpdateTime(xianZai);

        try {
            submissionMapper.insert(tiJiaoJiLu);
        } catch (DuplicateKeyException ex) {
            // 并发的时候可能两个请求同时插，唯一索引会拦住一个
            // 这时候再查一次，能查到就按幂等处理，查不到说明不是 clientToken 冲突，原样抛
            SubmitResultVO chongFuJieGuo =
                    anKeHuDuanLingPaiChaZhao(biaoDan.getId(), request.getClientToken());
            if (chongFuJieGuo != null) {
                chongFuJieGuo.setDuplicated(true);
                return chongFuJieGuo;
            }
            throw ex;
        }

        // 主表插完再写竖表和附件，顺序不能反，竖表要 submissionId
        xieRuZiDuanZhi(biaoDan.getId(), tiJiaoJiLu.getId(), jieGou,
                request.getValues(), request.getSubforms());
        bangDingFuJian(biaoDan.getId(), tiJiaoJiLu.getId(), request.getAttachments());

        if (fangWenJieGuo.getShareLink() != null) {
            shareLinkService.consume(fangWenJieGuo.getShareLink().getId());
        }

        gengXinRiTongJi(biaoDan.getId(), tiJiaoJiLu.getChannel());
        faBuAiShiJian(tiJiaoJiLu.getId(), biaoDan.getId());

        SubmitResultVO jieGuo = new SubmitResultVO();
        jieGuo.setSubmissionId(tiJiaoJiLu.getId());
        jieGuo.setSubmissionNo(tiJiaoJiLu.getSubmissionNo());
        jieGuo.setSubmittedAt(xianZai);
        jieGuo.setAiStatus(tiJiaoJiLu.getAiStatus());

        // 提交后的提示语可以在表单设置里配，没配就用默认这句
        Map<String, Object> sheZhi = quSchemaSheZhi(jieGou);
        Object tiShiYuZhi = sheZhi.get("messageAfterSubmit");
        if (StringUtils.hasText((String) tiShiYuZhi)) {
            jieGuo.setMessage(String.valueOf(tiShiYuZhi));
        } else {
            jieGuo.setMessage("提交成功，感谢配合");
        }
        return jieGuo;
    }

    public String saveDraft(String code, SubmitRequest request) {
        FormTemplate biaoDan = formService.findByCode(code);

        // 草稿按表单 + 提交人存，同一个人同一张表单只留一份，后存的覆盖前面的
        String key = DRAFT_PREFIX + biaoDan.getCode() + ":" + quTiJiaoRenBiaoShi(null);
        String caoGaoId = java.util.UUID.randomUUID().toString();

        Map<String, Object> caoGao = new HashMap<>();
        caoGao.put("draftId", caoGaoId);
        caoGao.put("values", request.getValues());
        caoGao.put("subforms", request.getSubforms());
        caoGao.put("updateTime", LocalDateTime.now());

        // 草稿放 7 天，再久也没啥意义，还占 Redis 内存
        LocalCache.getInstance().set(key, JsonUtils.toJson(caoGao), 7 * 24 * 3600);
        return caoGaoId;
    }

    public Map<String, Object> getDraft(String code) {
        FormTemplate biaoDan = formService.findByCode(code);
        String key = DRAFT_PREFIX + biaoDan.getCode() + ":" + quTiJiaoRenBiaoShi(null);
        String json = LocalCache.getInstance().get(key);

        if (json == null) {
            return Map.of();
        }
        return JsonUtils.toMap(json);
    }

    public UniqueVO checkUnique(String code, UniqueRequest request) {
        FormTemplate biaoDan = formService.findByCode(code);

        Map<String, Object> ziDuanZhi;
        if (request.getFields() == null) {
            ziDuanZhi = Map.of();
        } else {
            ziDuanZhi = request.getFields();
        }

        // 没传 fields 就退化成单字段唯一，兼容老前端
        if (ziDuanZhi.isEmpty() && request.getValue() != null) {
            ziDuanZhi = Map.of(request.getFieldKey(), request.getValue());
        }

        boolean yiCunZai = weiYiZhiYiCunZai(biaoDan.getId(), request.getFieldKey(), ziDuanZhi);

        if (yiCunZai) {
            return new UniqueVO(!yiCunZai, "该值已提交过");
        }
        return new UniqueVO(!yiCunZai, null);
    }

    public Map<String, Object> result(String code, String submissionNo) {
        FormTemplate biaoDan = formService.findByCode(code);

        LambdaQueryWrapper<FormSubmission> chaXun = new LambdaQueryWrapper<FormSubmission>()
                .eq(FormSubmission::getFormId, biaoDan.getId())
                .eq(FormSubmission::getSubmissionNo, submissionNo)
                .eq(FormSubmission::getDeleted, 0);
        FormSubmission tiJiaoJiLu = submissionMapper.selectOne(chaXun);

        if (tiJiaoJiLu == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "提交记录不存在");
        }

        Map<String, Object> jieGuo = new LinkedHashMap<>();
        jieGuo.put("submissionId", tiJiaoJiLu.getId());
        jieGuo.put("submissionNo", tiJiaoJiLu.getSubmissionNo());
        jieGuo.put("status", tiJiaoJiLu.getStatus());
        jieGuo.put("aiLevel", tiJiaoJiLu.getAiLevel());
        jieGuo.put("submittedAt", tiJiaoJiLu.getCreateTime());
        return jieGuo;
    }

    private SubmitResultVO anKeHuDuanLingPaiChaZhao(Long formId, String clientToken) {
        LambdaQueryWrapper<FormSubmission> chaXun = new LambdaQueryWrapper<FormSubmission>()
                .eq(FormSubmission::getFormId, formId)
                .eq(FormSubmission::getClientToken, clientToken)
                .eq(FormSubmission::getDeleted, 0);
        FormSubmission tiJiaoJiLu = submissionMapper.selectOne(chaXun);

        if (tiJiaoJiLu == null) {
            return null;
        }

        SubmitResultVO jieGuo = new SubmitResultVO();
        jieGuo.setSubmissionId(tiJiaoJiLu.getId());
        jieGuo.setSubmissionNo(tiJiaoJiLu.getSubmissionNo());
        jieGuo.setSubmittedAt(tiJiaoJiLu.getCreateTime());
        jieGuo.setAiStatus(tiJiaoJiLu.getAiStatus());
        jieGuo.setMessage("提交成功，感谢配合");
        return jieGuo;
    }

    private void xieRuZiDuanZhi(Long formId, Long submissionId, FormSchema jieGou,
                                Map<String, Object> zhiJi, Map<String, Object> ziBiaoDanZhi) {
        // dataFields 已经把布局组件过滤掉了，这里拿到的都是真正存数据的字段
        List<FieldSchema> shuJuZiDuan = ValidationEngine.dataFields(jieGou);

        for (FieldSchema ziDuan : shuJuZiDuan) {
            Object zhi = zhiJi.get(ziDuan.getKey());

            // 子表单的值可能在 values 里，也可能在单独的 subforms 里，两边都找一下
            if (zhi == null && "subform".equals(ziDuan.getType()) && ziBiaoDanZhi != null) {
                zhi = ziBiaoDanZhi.get(ziDuan.getKey());
            }

            if (zhi == null) {
                continue;
            }

            FormSubmissionValue hang = new FormSubmissionValue();
            hang.setSubmissionId(submissionId);
            hang.setFormId(formId);
            hang.setFieldKey(ziDuan.getKey());

            // 这里故意多转了一次，看着有点笨，但跟原来的分支顺序一模一样
            // 数字字段转不出来的时候会落到最后的文本分支，别提前 return，不然值就丢了
            if ("number".equals(ziDuan.getType()) && zhuanXiaoShu(zhi) != null) {
                hang.setValueNum(zhuanXiaoShu(zhi));
            } else if ("date".equals(ziDuan.getType()) && zhuanRiQi(zhi) != null) {
                hang.setValueDate(zhuanRiQi(zhi));
            } else if ("subform".equals(ziDuan.getType()) || "checkbox".equals(ziDuan.getType())
                    || zhi instanceof Map || zhi instanceof List) {
                // 复杂结构统一存 JSON，方便原样取回来
                hang.setValueJson(JsonUtils.toJson(zhi));
            } else {
                hang.setValueText(jiaMiMinGanZiDuan(ziDuan, guiFanHua(zhi)));
            }

            valueMapper.insert(hang);
        }
    }

    private void bangDingFuJian(Long formId, Long submissionId, List<AttachmentRef> fuJianLieBiao) {
        if (fuJianLieBiao == null || fuJianLieBiao.isEmpty()) {
            return;
        }

        for (AttachmentRef fuJianYinYong : fuJianLieBiao) {
            FormAttachment fuJian = attachmentMapper.selectById(fuJianYinYong.getFileId());

            // 必须是本表单的、还没被绑过的临时附件，不然就是有人在瞎传 fileId
            if (fuJian == null || !formId.equals(fuJian.getFormId())
                    || !"TEMP".equals(fuJian.getStatus())) {
                throw new BizException(ErrorCode.PARAM_ERROR, "附件不存在或已被使用");
            }

            fuJian.setSubmissionId(submissionId);

            // fieldKey 前端传了就用前端的，没传就保留附件上传时记的那个
            if (StringUtils.hasText(fuJianYinYong.getFieldKey())) {
                fuJian.setFieldKey(fuJianYinYong.getFieldKey());
            }

            fuJian.setStatus("BOUND");
            attachmentMapper.updateById(fuJian);
        }
    }

    private boolean weiYiZhiYiCunZai(Long formId, String fieldKey, Map<String, Object> zhiJi) {
        if (zhiJi == null || zhiJi.isEmpty()) {
            return false;
        }

        // 这段 SQL 是动态拼的，每个组合字段加一个 EXISTS
        // 参数顺序跟 append 的顺序必须一一对应，改的时候小心点
        StringBuilder sql = new StringBuilder(
                "SELECT COUNT(*) FROM form_submission s WHERE s.form_id = ? AND s.deleted = 0");
        List<Object> canShuLieBiao = new ArrayList<>();
        canShuLieBiao.add(formId);

        for (Map.Entry<String, Object> entry : zhiJi.entrySet()) {
            sql.append(" AND EXISTS (SELECT 1 FROM form_submission_value v WHERE v.submission_id = s.id")
                    .append(" AND v.field_key = ? AND v.value_text = ?)");
            canShuLieBiao.add(entry.getKey());
            canShuLieBiao.add(guiFanHua(entry.getValue()));
        }

        Long shuLiang = jdbcTemplate.queryForObject(sql.toString(), Long.class, canShuLieBiao.toArray());
        return shuLiang != null && shuLiang > 0;
    }

    private boolean wenJianYiCunZai(Long formId, Map<String, Object> wenJian) {
        Object wenJianId = wenJian.get("fileId");
        if (wenJianId == null) {
            return false;
        }

        FormAttachment fuJian;
        try {
            fuJian = attachmentMapper.selectById(Long.valueOf(String.valueOf(wenJianId)));
        } catch (NumberFormatException ex) {
            // fileId 不是数字，肯定是前端传歪了，直接当不存在
            return false;
        }

        return fuJian != null && formId.equals(fuJian.getFormId());
    }

    private void gengXinRiTongJi(Long formId, String quDao) {
        try {
            // 按天累加，有就更新，没有就插入。统计失败不能影响提交，所以整段包在 try 里
            String quDaoJson = JsonUtils.toJson(Map.of(quDao == null ? "LINK" : quDao, 1));
            jdbcTemplate.update(
                    "INSERT INTO form_stats_daily(form_id,stat_date,pv,uv,submit_count,valid_count,channel_json,create_time,update_time) "
                            + "VALUES (?,date('now','localtime'),1,1,1,1,?,datetime('now','localtime'),datetime('now','localtime')) "
                            + "ON CONFLICT(form_id,stat_date) DO UPDATE SET pv=pv+1, uv=uv+1, submit_count=submit_count+1, "
                            + "valid_count=valid_count+1, update_time=datetime('now','localtime')",
                    formId, quDaoJson);
        } catch (Exception ex) {
            log.warn("更新日统计失败 formId={}", formId, ex);
        }
    }

    private void faBuAiShiJian(Long submissionId, Long formId) {
        try {
            // 进程内事件，提交事务提交成功后 AI 模块才异步检测，
            // 发事件本身不会失败，这里 try 是给以后换 MQ 留的口子
            eventPublisher.publishEvent(new AiCheckRequestedEvent(submissionId, formId));
        } catch (Exception ex) {
            log.warn("AI 检测事件发送失败，已降级 submissionId={}", submissionId, ex);
        }
    }

    private Map<String, Object> quSchemaSheZhi(FormSchema jieGou) {
        JsonNode sheZhi = jieGou.getSettings();
        if (sheZhi == null || !sheZhi.isObject()) {
            return Map.of();
        }
        return JsonUtils.toMap(sheZhi.toString());
    }

    private String panDuanQuDao(SubmitRequest request, AccessControlService.AccessResult fangWenJieGuo) {
        // 前端传了 channel 就用前端的，没传再看是不是分享链接进来的
        if (request.getMeta() != null && StringUtils.hasText(request.getMeta().getChannel())) {
            return request.getMeta().getChannel();
        }
        if (fangWenJieGuo.getShareLink() == null) {
            return "LINK";
        }
        return "SHARE";
    }

    private String quTiJiaoRenBiaoShi(String ip) {
        CurrentUser dangQianYongHu = CurrentUserHolder.getOrNull();
        if (dangQianYongHu != null) {
            return "u:" + dangQianYongHu.getId();
        }
        if (ip == null) {
            return "ip:anonymous";
        }
        return "ip:" + ip;
    }

    private String jiaMiMinGanZiDuan(FieldSchema ziDuan, String wenBen) {
        JsonNode aiSheZhi = ziDuan.getAi();

        boolean minGan = false;
        if (aiSheZhi != null) {
            minGan = aiSheZhi.path("sensitive").asBoolean(false);
        }

        if (minGan) {
            return cryptoService.encrypt(wenBen);
        }
        return wenBen;
    }

    private String guiFanHua(Object zhi) {
        if (zhi == null) {
            return "";
        }

        String wenBen = String.valueOf(zhi).trim();

        // 手机号原样留着，因为里面有加号横杠的反而可能是国际号码，
        // 这个判断跟唯一性查询那边要对齐，别一边清洗一边不清洗
        if (wenBen.matches("^1[3-9]\\d{9}$")) {
            return wenBen;
        }
        return wenBen.replaceAll("[\\s\\-+()]", "");
    }

    private BigDecimal zhuanXiaoShu(Object zhi) {
        if (zhi instanceof BigDecimal) {
            return (BigDecimal) zhi;
        }
        if (zhi instanceof Number) {
            Number shuZi = (Number) zhi;
            return new BigDecimal(shuZi.toString());
        }
        try {
            return new BigDecimal(String.valueOf(zhi).trim());
        } catch (NumberFormatException ex) {
            return null;
        }
    }

    private LocalDateTime zhuanRiQi(Object zhi) {
        if (zhi instanceof LocalDateTime) {
            return (LocalDateTime) zhi;
        }
        if (zhi == null) {
            return null;
        }
        try {
            String wenBen = String.valueOf(zhi).trim();
            // 只有日期没时间的补个零点，跟校验引擎那边保持一致
            if (wenBen.length() == 10) {
                return LocalDateTime.parse(wenBen + "T00:00:00");
            }
            return LocalDateTime.parse(wenBen);
        } catch (Exception ex) {
            return null;
        }
    }
}
