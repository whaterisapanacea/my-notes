package com.hsxa.form.ai.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.hsxa.form.ai.entity.AiCheckResult;
import com.hsxa.form.ai.entity.AiReviewRecord;
import com.hsxa.form.ai.mapper.AiCheckResultMapper;
import com.hsxa.form.ai.mapper.AiReviewRecordMapper;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.api.PageResult;
import com.hsxa.form.common.audit.AuditActions;
import com.hsxa.form.common.audit.AuditEvent;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.common.trace.TraceContext;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.form.entity.FormTemplate;
import com.hsxa.form.form.schema.FieldSchema;
import com.hsxa.form.form.schema.FormSchema;
import com.hsxa.form.form.service.FormAccessService;
import com.hsxa.form.form.service.FormService;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.security.model.CurrentUser;
import com.hsxa.form.submission.entity.FormSubmission;
import com.hsxa.form.submission.mapper.FormSubmissionMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import com.hsxa.form.common.event.AiCheckRequestedEvent;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.scheduling.annotation.Async;
import org.springframework.transaction.event.TransactionalEventListener;
import org.springframework.transaction.event.TransactionPhase;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** AI 检测编排：消费 MQ、调用 Python 服务、落库、复核与配置。 */
@Service
/**
 * AiService —— 服务层，Controller 调的就是它。别在里面写太绕的东西，后面维护的人会骂街的。
 */
public class AiService {

    private static final Logger log = LoggerFactory.getLogger(AiService.class);

    private final AiClient aiClient;
    private final AiCheckResultMapper checkMapper;
    private final AiReviewRecordMapper reviewMapper;
    private final FormSubmissionMapper submissionMapper;
    private final FormService formService;
    private final FormAccessService accessService;
    private final JdbcTemplate jdbcTemplate;
    private final ApplicationEventPublisher eventPublisher;

    public AiService(AiClient aiClient, AiCheckResultMapper checkMapper, AiReviewRecordMapper reviewMapper,
                     FormSubmissionMapper submissionMapper, FormService formService,
                     FormAccessService accessService, JdbcTemplate jdbcTemplate,
                     ApplicationEventPublisher eventPublisher) {


        this.aiClient = aiClient;
        this.checkMapper = checkMapper;
        this.reviewMapper = reviewMapper;
        this.submissionMapper = submissionMapper;
        this.formService = formService;
        this.accessService = accessService;
        this.jdbcTemplate = jdbcTemplate;
        this.eventPublisher = eventPublisher;
    }

    // 提交事务提交成功后触发，AI 检测放后台线程，不挡提交接口
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
    @Async
    public void onAiCheckRequested(AiCheckRequestedEvent shiJian) {
        try {
            check(shiJian.getSubmissionId());
        } catch (Exception cuoWu) {
            // 检测挂了不能影响别的功能，打条日志接着跑
            log.warn("AI 检测失败，已降级 submissionId={}", shiJian.getSubmissionId(), cuoWu);
        }
    }

    @Transactional
    public Map<String, Object> check(Long submissionId) {
        FormSubmission tiJiao = submissionMapper.selectById(submissionId);
        if (tiJiao == null) {
            return Map.of("status", "SKIPPED");
        }
        FormTemplate biaoDan = formService.findForm(tiJiao.getFormId());

        // 表单没开 AI 就别白跑模型了，直接写个 SKIPPED 完事
        if (!Integer.valueOf(1).equals(biaoDan.getAiEnabled())) {
            saveResult(tiJiao, degraded("SKIPPED", "表单未启用 AI"));
            return Map.of("status", "SKIPPED");
        }

        Map<String, Object> qingQiuNeiRong = buildPayload(tiJiao, biaoDan);
        Map<String, Object> xiangYing;
        try {
            xiangYing = aiClient.check(qingQiuNeiRong);
            if (xiangYing == null) {
                throw new IllegalStateException("AI 服务返回空响应");
            }
        } catch (Exception cuoWu) {
            // 外部服务挂了不能卡住提交，降级成 DEGRADED 继续走
            log.warn("AI 服务不可用，已降级 submissionId={}", submissionId, cuoWu);
            xiangYing = degraded("DEGRADED", "AI 服务不可用，已降级");
        }
        saveResult(tiJiao, xiangYing);
        return xiangYing;
    }

    public PageResult<Map<String, Object>> results(Long formId, int page, int size, String level,
                                                   String reviewStatus) {
        FormTemplate biaoDan = formService.findForm(formId);
        requireAiReview(biaoDan);

        // 查询条件一个个拼上去，空字符串就不加条件
        LambdaQueryWrapper<AiCheckResult> chaXunTiaoJian = new LambdaQueryWrapper<AiCheckResult>()
                .eq(AiCheckResult::getFormId, formId)
                .eq(StringUtils.hasText(level), AiCheckResult::getLevel, level)
                .eq(StringUtils.hasText(reviewStatus), AiCheckResult::getReviewStatus, reviewStatus)
                .orderByDesc(AiCheckResult::getCreateTime);
        Page<AiCheckResult> fenYeJieGuo = checkMapper.selectPage(new Page<>(page, size), chaXunTiaoJian);

        // 分页结果里是实体，前端要的是 VO，一条条转一下
        List<Map<String, Object>> lieBiao = new ArrayList<>();
        for (AiCheckResult yiTiao : fenYeJieGuo.getRecords()) {
            lieBiao.add(resultVO(yiTiao));
        }
        return new PageResult<>(page, size, fenYeJieGuo.getTotal(), lieBiao);
    }

    public Map<String, Object> detail(Long formId, Long checkId) {
        FormTemplate biaoDan = formService.findForm(formId);
        requireAiReview(biaoDan);
        AiCheckResult yiTiao = findCheck(formId, checkId);
        Map<String, Object> jieGuo = resultVO(yiTiao);

        // 顺手把对应的提交单号带上，页面上看详情的时候要用
        jieGuo.put("submission", submissionMapper.selectById(yiTiao.getSubmissionId()) == null
                ? Map.of() : Map.of("id", yiTiao.getSubmissionId(),
                "submissionNo", submissionMapper.selectById(yiTiao.getSubmissionId()).getSubmissionNo()));
        return jieGuo;
    }

    @Transactional
    public Map<String, Object> review(Long formId, Long checkId, String result, String remark) {
        FormTemplate biaoDan = formService.findForm(formId);
        requireAiReview(biaoDan);

        // 复核结论就三种，别的都不认
        if (!List.of("CONFIRMED", "FALSE_POSITIVE", "IGNORED").contains(result)) {
            throw new BizException(ErrorCode.PARAM_ERROR, "不支持的复核结论");
        }
        AiCheckResult yiTiao = findCheck(formId, checkId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        AiReviewRecord fuHeJiLu = new AiReviewRecord();
        fuHeJiLu.setCheckId(checkId);
        fuHeJiLu.setSubmissionId(yiTiao.getSubmissionId());
        fuHeJiLu.setFormId(formId);
        fuHeJiLu.setResult(result);
        fuHeJiLu.setRemark(remark);
        fuHeJiLu.setReviewerId(dangQianYongHu.getId());
        fuHeJiLu.setCreateTime(LocalDateTime.now());
        reviewMapper.insert(fuHeJiLu);

        // 检测记录的状态改掉，不然列表里还显示待复核
        yiTiao.setReviewStatus(result);
        yiTiao.setUpdateTime(LocalDateTime.now());
        checkMapper.updateById(yiTiao);

        // 提交记录也跟着改，确认是真问题的话标记为可疑
        FormSubmission tiJiao = submissionMapper.selectById(yiTiao.getSubmissionId());
        if (tiJiao != null) {
            tiJiao.setReviewStatus(result);
            if ("CONFIRMED".equals(result)) {
                tiJiao.setStatus("SUSPICIOUS");
            }
            submissionMapper.updateById(tiJiao);
        }

        // 复核操作要记审计日志，谁在什么时候改了啥都得留痕
        eventPublisher.publishEvent(AuditEvent.builder()
                .traceId(TraceContext.getTraceId())
                .userId(dangQianYongHu.getId()).userName(dangQianYongHu.getUsername())
                .action(AuditActions.AI_REVIEW)
                .resourceType("AI_CHECK").resourceId(String.valueOf(checkId))
                .detail(Map.of("result", result, "formId", formId))
                .result("SUCCESS").build());
        return detail(formId, checkId);
    }

    @Transactional
    public Map<String, Object> retry(Long formId, Long checkId) {
        FormTemplate biaoDan = formService.findForm(formId);
        requireAiReview(biaoDan);
        AiCheckResult yiTiao = findCheck(formId, checkId);

        // 状态打回 PENDING 再扔回队列里重跑一遍
        yiTiao.setStatus("PENDING");
        checkMapper.updateById(yiTiao);
        check(yiTiao.getSubmissionId());
        return Map.of("queued", true);
    }

    public Map<String, Object> config(Long formId) {
        FormTemplate biaoDan = formService.findForm(formId);
        requireAiReview(biaoDan);

        // 配置存在 sys_config 表里，key 是拼出来的，一张表单一份
        List<String> hangLieBiao = jdbcTemplate.queryForList(
                "SELECT config_value FROM sys_config WHERE config_key = ?", String.class,
                "ai.form." + formId + ".config");
        if (hangLieBiao.isEmpty()) {
            // 没配过就给一套默认值，权重先按经验来
            return Map.of("enabled", biaoDan.getAiEnabled() != null && biaoDan.getAiEnabled() == 1,
                    "policy", biaoDan.getAiPolicy() == null ? "MONITOR" : biaoDan.getAiPolicy(),
                    "weights", Map.of("semantic", 0.35, "duplicate", 0.20, "outlier", 0.20,
                            "behavior", 0.15, "rule", 0.10));
        }
        return JsonUtils.toMap(hangLieBiao.get(0));
    }

    @Transactional
    public Map<String, Object> updateConfig(Long formId, Map<String, Object> config) {
        FormTemplate biaoDan = formService.findForm(formId);
        requireAiReview(biaoDan);

        String zhi = JsonUtils.toJson(config == null ? Map.of() : config);

        // 有就更新没有就插入，ON DUPLICATE KEY 一把梭
        jdbcTemplate.update("INSERT INTO sys_config(config_key,config_value,value_type,update_by,update_time) "
                        + "VALUES(?,?,'JSON',?,datetime('now','localtime')) ON CONFLICT(config_key) DO UPDATE SET config_value=VALUES(config_value), "
                        + "update_by=VALUES(update_by), update_time=datetime('now','localtime')",
                "ai.form." + formId + ".config", zhi, CurrentUserHolder.userIdOrNull());
        return config(formId);
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> health() {
        try {
            Map<String, Object> jianKangJieGuo = aiClient.health();
            return jianKangJieGuo == null ? Map.of("status", "DEGRADED", "degraded", true) : jianKangJieGuo;
        } catch (Exception cuoWu) {
            return Map.of("status", "DEGRADED", "degraded", true, "detail", "AI 服务不可用");
        }
    }

    public List<Map<String, Object>> models() {
        return List.of(Map.of("id", "rule-stat-only", "name", "规则+统计检测（无需外部 Key）", "available", true));
    }

    private Map<String, Object> buildPayload(FormSubmission tiJiao, FormTemplate biaoDan) {
        FormSchema moBan = loadSchema(biaoDan);
        List<Map<String, Object>> ziDuanLieBiao = new ArrayList<>();

        // 只把真正要填的字段送过去，分组、分割线那些没意义
        for (FieldSchema ziDuan : com.hsxa.form.validation.ValidationEngine.dataFields(moBan)) {
            Map<String, Object> yiXiang = new LinkedHashMap<>();
            yiXiang.put("key", ziDuan.getKey());
            yiXiang.put("label", ziDuan.getLabel());
            yiXiang.put("type", ziDuan.getType());
            yiXiang.put("required", ziDuan.getRequired());
            if (ziDuan.getAi() != null) {
                yiXiang.put("sensitive", ziDuan.getAi().path("sensitive").asBoolean(false));
            }
            ziDuanLieBiao.add(yiXiang);
        }

        Map<String, Object> qingQiuNeiRong = new LinkedHashMap<>();
        qingQiuNeiRong.put("submissionId", tiJiao.getId());
        qingQiuNeiRong.put("formId", biaoDan.getId());
        qingQiuNeiRong.put("formTitle", biaoDan.getName());
        qingQiuNeiRong.put("fields", ziDuanLieBiao);
        qingQiuNeiRong.put("values", JsonUtils.toMap(tiJiao.getDataJson()));
        // 历史提交：查重和离群都要拿它当参照。
        // 以前这里写死成空列表，结果 L2 两层永远算 0 分，等于白搭。
        List<Map<String, Object>> liShiLieBiao = new ArrayList<>();
        LambdaQueryWrapper<FormSubmission> liShiChaXun = new LambdaQueryWrapper<FormSubmission>()
                .eq(FormSubmission::getFormId, tiJiao.getFormId())
                .eq(FormSubmission::getDeleted, 0)
                .ne(FormSubmission::getId, tiJiao.getId())
                .orderByDesc(FormSubmission::getCreateTime)
                .last("LIMIT 20");
        for (FormSubmission liShi : submissionMapper.selectList(liShiChaXun)) {
            Map<String, Object> yiTiao = new LinkedHashMap<>();
            yiTiao.put("values", JsonUtils.toMap(liShi.getDataJson()));
            if (liShi.getSubmitterIp() != null) {
                // ip 不传明文，统一哈希后再给检测服务
                yiTiao.put("ipHash", suanSha256(liShi.getSubmitterIp()));
            }
            liShiLieBiao.add(yiTiao);
        }
        qingQiuNeiRong.put("history", liShiLieBiao);

        // 填写行为：耗时和来源都给过去，行为层要用
        Map<String, Object> xingWei = new LinkedHashMap<>();
        xingWei.put("durationMs", tiJiao.getDurationMs());
        if (tiJiao.getSubmitterIp() != null) {
            xingWei.put("ipHash", suanSha256(tiJiao.getSubmitterIp()));
        }
        if (tiJiao.getDeviceId() != null) {
            xingWei.put("deviceHash", suanSha256(tiJiao.getDeviceId()));
        }
        qingQiuNeiRong.put("behavior", xingWei);

        return qingQiuNeiRong;
    }

    // 给 ip/设备指纹算个哈希，检测服务只认哈希不认明文
    private String suanSha256(String yuanWen) {
        try {
            java.security.MessageDigest zhaiYao = java.security.MessageDigest.getInstance("SHA-256");
            byte[] ziJie = zhaiYao.digest(yuanWen.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            StringBuilder jieGuo = new StringBuilder();
            for (byte b : ziJie) {
                jieGuo.append(String.format("%02x", b));
            }
            return jieGuo.toString();
        } catch (Exception ex) {
            // 算不出来就返回 null，检测服务那边会跳过相关的判断
            return null;
        }
    }

    private FormSchema loadSchema(FormTemplate biaoDan) {
        if (biaoDan.getCurrentVersionId() == null) {
            return new FormSchema();
        }
        FormSchema moBan = JsonUtils.fromJson(
                formService.findVersion(biaoDan.getId(), biaoDan.getCurrentVersionId()).getSchemaJson(), FormSchema.class);
        return moBan == null ? new FormSchema() : moBan;
    }

    private void saveResult(FormSubmission tiJiao, Map<String, Object> xiangYing) {
        LocalDateTime xianZai = LocalDateTime.now();
        AiCheckResult jieGuo = checkMapper.selectOne(new LambdaQueryWrapper<AiCheckResult>()
                .eq(AiCheckResult::getSubmissionId, tiJiao.getId()));

        // 同一个提交只留一条检测结果，有就更新没有就新建
        if (jieGuo == null) {
            jieGuo = new AiCheckResult();
            jieGuo.setCreateTime(xianZai);
        }
        jieGuo.setSubmissionId(tiJiao.getId());
        jieGuo.setFormId(tiJiao.getFormId());
        jieGuo.setStatus(str(xiangYing.get("status"), "SUCCESS"));
        jieGuo.setScore(decimal(xiangYing.get("score")));
        jieGuo.setLevel(str(xiangYing.get("level"), "LOW"));
        jieGuo.setCategories(JsonUtils.toJson(xiangYing.get("categories")));
        jieGuo.setReasons(JsonUtils.toJson(xiangYing.get("reasons")));
        jieGuo.setSignals(JsonUtils.toJson(xiangYing.get("signals")));
        jieGuo.setModel(str(xiangYing.get("model"), "rule-stat-only"));
        jieGuo.setPromptVersion(str(xiangYing.get("promptVersion"), "v1.0"));
        Object yanChi = xiangYing.get("latencyMs");
        jieGuo.setLatencyMs(yanChi instanceof Number shuZhi ? shuZhi.intValue() : null);
        jieGuo.setErrorMsg(str(xiangYing.get("errorMsg"), null));
        if (jieGuo.getReviewStatus() == null) {
            jieGuo.setReviewStatus("PENDING");
        }
        jieGuo.setUpdateTime(xianZai);
        if (jieGuo.getId() == null) {
            checkMapper.insert(jieGuo);
        } else {
            checkMapper.updateById(jieGuo);
        }

        // 检测结论回写到提交记录上，列表页直接读这几个字段
        tiJiao.setAiStatus(jieGuo.getStatus());
        tiJiao.setAiScore(jieGuo.getScore());
        tiJiao.setAiLevel(jieGuo.getLevel());
        FormTemplate biaoDan = formService.findForm(tiJiao.getFormId());
        if ("HIGH".equals(jieGuo.getLevel()) && "STRICT".equalsIgnoreCase(biaoDan.getAiPolicy())) {
            tiJiao.setStatus("SUSPICIOUS");
            tiJiao.setReviewStatus("PENDING");
        }
        submissionMapper.updateById(tiJiao);
    }

    // 降级结果，字段跟正常响应保持一致，前端不用特殊处理
    private Map<String, Object> degraded(String status, String message) {
        Map<String, Object> jieGuo = new LinkedHashMap<>();
        jieGuo.put("status", status);
        jieGuo.put("score", 0);
        jieGuo.put("level", "LOW");
        jieGuo.put("categories", List.of("ai_unavailable"));
        // 降级也要把原因记下来，人工复核时能看到为什么没检测
        List<Map<String, Object>> jiangJiYuanYin = new ArrayList<>();
        Map<String, Object> yiTiaoYuanYin = new LinkedHashMap<>();
        yiTiaoYuanYin.put("fieldKey", "*");
        yiTiaoYuanYin.put("category", "ai_unavailable");
        yiTiaoYuanYin.put("message", message);
        jiangJiYuanYin.add(yiTiaoYuanYin);
        jieGuo.put("reasons", jiangJiYuanYin);
        jieGuo.put("signals", Map.of());
        jieGuo.put("model", "rule-stat-only");
        jieGuo.put("promptVersion", "v1.0");
        jieGuo.put("errorMsg", message);
        return jieGuo;
    }

    private Map<String, Object> resultVO(AiCheckResult yiTiao) {
        Map<String, Object> jieGuo = new LinkedHashMap<>();
        jieGuo.put("id", yiTiao.getId());
        jieGuo.put("checkId", yiTiao.getId());
        jieGuo.put("submissionId", yiTiao.getSubmissionId());
        jieGuo.put("status", yiTiao.getStatus());
        jieGuo.put("score", yiTiao.getScore());
        jieGuo.put("level", yiTiao.getLevel());
        jieGuo.put("categories", JsonUtils.fromJson(yiTiao.getCategories(), List.class));
        jieGuo.put("reasons", JsonUtils.fromJson(yiTiao.getReasons(), List.class));
        jieGuo.put("signals", JsonUtils.fromJson(yiTiao.getSignals(), Map.class));
        jieGuo.put("model", yiTiao.getModel());
        jieGuo.put("reviewStatus", yiTiao.getReviewStatus());
        jieGuo.put("createTime", yiTiao.getCreateTime());
        return jieGuo;
    }

    private AiCheckResult findCheck(Long formId, Long checkId) {
        AiCheckResult yiTiao = checkMapper.selectById(checkId);
        if (yiTiao == null || !formId.equals(yiTiao.getFormId())) {
            throw new BizException(ErrorCode.NOT_FOUND, "AI 检测记录不存在");
        }
        return yiTiao;
    }

    private void requireAiReview(FormTemplate biaoDan) {
        accessService.requireDataView(biaoDan, CurrentUserHolder.get());
        if (!CurrentUserHolder.get().hasPermission("form:ai:review")) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }


    private static String str(Object zhi, String moRenZhi) {
        return zhi == null ? moRenZhi : String.valueOf(zhi);
    }

    private static BigDecimal decimal(Object zhi) {
        if (zhi == null) {
            return null;
        }
        try {
            return new BigDecimal(String.valueOf(zhi));
        } catch (NumberFormatException cuoWu) {
            // 转不成数字就当没有，别让一条脏数据把整个检测搞崩
            return null;
        }
    }
}
