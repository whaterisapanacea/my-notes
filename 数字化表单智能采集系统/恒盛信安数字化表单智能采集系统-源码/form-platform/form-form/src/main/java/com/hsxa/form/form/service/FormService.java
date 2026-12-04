package com.hsxa.form.form.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.api.PageResult;
import com.hsxa.form.common.audit.AuditActions;
import com.hsxa.form.common.audit.AuditEvent;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.common.trace.TraceContext;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.form.entity.FormPermission;
import com.hsxa.form.form.entity.FormTemplate;
import com.hsxa.form.form.entity.FormVersion;
import com.hsxa.form.form.mapper.FormPermissionMapper;
import com.hsxa.form.form.mapper.FormTemplateMapper;
import com.hsxa.form.form.mapper.FormVersionMapper;
import com.hsxa.form.form.model.FormCreateRequest;
import com.hsxa.form.form.model.FormDetailVO;
import com.hsxa.form.form.model.FormListItemVO;
import com.hsxa.form.form.model.FormSchemaVO;
import com.hsxa.form.form.model.FormUpdateRequest;
import com.hsxa.form.form.model.FormVersionVO;
import com.hsxa.form.form.model.PublishRequest;
import com.hsxa.form.form.model.SaveSchemaRequest;
import com.hsxa.form.form.schema.FieldSchema;
import com.hsxa.form.form.schema.FormSchema;
import com.hsxa.form.form.schema.FormSchemaTypes;
import com.hsxa.form.form.schema.FormSchemaValidator;
import com.hsxa.form.form.schema.SchemaError;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.security.entity.SysDept;
import com.hsxa.form.security.entity.SysUser;
import com.hsxa.form.security.mapper.SysDeptMapper;
import com.hsxa.form.security.mapper.SysUserMapper;
import com.hsxa.form.security.model.CurrentUser;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 表单这一摊子事都塞在这个类里了：列表、详情、新建、修改、发布、版本、回滚。
 *
 * 说实话一开始也想按职责拆成好几个类，后来发现拆完到处都要传 service，
 * 绕来绕去更晕，干脆就先堆一块儿。哪天真的看不下去了再拆，先这么写着。
 */
@Service
public class FormService {

    // 这几个集合就是白名单，接口传上来的值必须能在这里面找到，否则一律打回去
    private static final Set<String> ACCESS_MODES = Set.of("LOGIN", "ANONYMOUS", "PASSWORD", "WHITELIST", "LINK");
    private static final Set<String> LIMIT_PERIODS = Set.of("TOTAL", "DAY", "MONTH");
    private static final Set<String> AI_POLICIES = Set.of("MONITOR", "REVIEW", "STRICT");

    // 时间统一按上海时区算，别用服务器默认的，不然部署到国外就全乱了
    private static final ZoneId ZONE = ZoneId.of("Asia/Shanghai");

    private final FormTemplateMapper formMapper;
    private final FormVersionMapper versionMapper;
    private final FormPermissionMapper permissionMapper;
    private final FormAccessService accessService;
    private final FormSchemaValidator schemaValidator;
    private final SysUserMapper userMapper;
    private final SysDeptMapper deptMapper;
    private final JdbcTemplate jdbcTemplate;
    private final PasswordEncoder passwordEncoder;
    private final ApplicationEventPublisher eventPublisher;

    public FormService(FormTemplateMapper formMapper, FormVersionMapper versionMapper,
                       FormPermissionMapper permissionMapper, FormAccessService accessService,
                       FormSchemaValidator schemaValidator, SysUserMapper userMapper,
                       SysDeptMapper deptMapper, JdbcTemplate jdbcTemplate,
                       PasswordEncoder passwordEncoder, ApplicationEventPublisher eventPublisher) {
        // 依赖确实有点多，不过每个都有人用，不是凑数的
        this.formMapper = formMapper;
        this.versionMapper = versionMapper;
        this.permissionMapper = permissionMapper;
        this.accessService = accessService;
        this.schemaValidator = schemaValidator;
        this.userMapper = userMapper;
        this.deptMapper = deptMapper;
        this.jdbcTemplate = jdbcTemplate;
        this.passwordEncoder = passwordEncoder;
        this.eventPublisher = eventPublisher;
    }

    public PageResult<FormListItemVO> list(int page, int size, String keyword, String status) {
        // 先把当前登录人拿到手，后面判断数据范围全靠它
        CurrentUser dangQianYongHu = CurrentUserHolder.get();

        LambdaQueryWrapper<FormTemplate> tiaoJian = new LambdaQueryWrapper<>();

        // 状态是可选条件，传了才拼，没传就查全部
        // 这里千万别写成无条件 eq，不然 status 为 null 的时候一条都查不出来
        if (StringUtils.hasText(status)) {
            tiaoJian.eq(FormTemplate::getStatus, status);
        }

        // 关键字要在名称和编码里都能搜到
        // and 包一层是必须的，不然 or 会把前面的 status 条件给冲掉，我一开始就踩过这个坑
        if (StringUtils.hasText(keyword)) {
            tiaoJian.and(w -> w.like(FormTemplate::getName, keyword)
                    .or().like(FormTemplate::getCode, keyword));
        }

        // 不是超管也不是表单管理员，就只能看自己的一亩三分地
        boolean nengKanQuanBu = shiFouNengKanQuanBu(dangQianYongHu);
        if (!nengKanQuanBu) {
            // ACL 里明确授权给我的表单
            List<Long> aclBiaoDanIds = quAclBiaoDanIds(dangQianYongHu);

            // 部门管理员可以看自己部门及下面所有子部门
            List<Long> buMenIds;
            if (dangQianYongHu.hasRole("DEPT_ADMIN")) {
                buMenIds = quBuMenZiShu(dangQianYongHu.getDeptId());
            } else {
                buMenIds = List.of();
            }

            tiaoJian.and(w -> {
                // 自己建的，肯定能看
                w.eq(FormTemplate::getOwnerId, dangQianYongHu.getId());

                if (!buMenIds.isEmpty()) {
                    w.or().in(FormTemplate::getDeptId, buMenIds);
                }

                if (!aclBiaoDanIds.isEmpty()) {
                    w.or().in(FormTemplate::getId, aclBiaoDanIds);
                }

                // 有查看权限的人，已发布的表单也让他看
                if (dangQianYongHu.hasPermission("form:template:view")) {
                    w.or().eq(FormTemplate::getStatus, "PUBLISHED");
                }
            });
        }

        // 最近改过的排前面，符合正常人的使用习惯
        tiaoJian.orderByDesc(FormTemplate::getUpdateTime);

        Page<FormTemplate> fenYeJieGuo = formMapper.selectPage(new Page<>(page, size), tiaoJian);
        List<FormTemplate> dangQianYe = fenYeJieGuo.getRecords();
        List<FormListItemVO> lieBiao = zhuanLieBiaoXiang(dangQianYe);

        return new PageResult<>(page, size, fenYeJieGuo.getTotal(), lieBiao);
    }

    public FormDetailVO detail(Long formId) {
        // findForm 里已经判过空了，不存在会直接抛异常
        FormTemplate biaoDan = findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();

        // 能不能看交给权限服务，这边不重复写一遍规则，省得以后改漏
        accessService.requireView(biaoDan, dangQianYongHu);

        // 详情页展示的是草稿，已发布的版本去版本列表里看
        FormVersion caoGao = getOrCreateDraft(biaoDan);

        FormDetailVO xiangQing = new FormDetailVO();
        String suoYouRen = quSuoYouRenMing(biaoDan.getOwnerId());
        String buMenMing = quBuMenMing(biaoDan.getDeptId());
        long tiJiaoShu = tongJiTiJiaoShu(biaoDan.getId());
        tianChongLieBiaoXiang(xiangQing, biaoDan, suoYouRen, buMenMing, tiJiaoShu);

        xiangQing.setSubmitLimit(biaoDan.getSubmitLimit());
        xiangQing.setLimitPeriod(biaoDan.getLimitPeriod());
        xiangQing.setStartTime(biaoDan.getStartTime());
        xiangQing.setEndTime(biaoDan.getEndTime());
        xiangQing.setQuota(biaoDan.getQuota());
        xiangQing.setVersionNo(caoGao.getVersionNo());
        xiangQing.setSchema(JsonUtils.readTree(caoGao.getSchemaJson()));

        return xiangQing;
    }

    @Transactional
    public FormDetailVO create(FormCreateRequest request) {
        CurrentUser dangQianYongHu = CurrentUserHolder.get();

        // 编码没传就自动生成一个，传了就先规范一下大小写
        String bianMa = guiFanHuaBianMa(request.getCode());
        if (bianMaShiFouCunZai(bianMa)) {
            throw new BizException(ErrorCode.CONFLICT, "表单编码已存在：" + bianMa);
        }

        LocalDateTime xianZai = LocalDateTime.now();

        FormTemplate biaoDan = new FormTemplate();
        biaoDan.setCode(bianMa);
        biaoDan.setName(request.getName().trim());
        biaoDan.setDescription(request.getDescription());
        biaoDan.setCategoryId(request.getCategoryId());
        biaoDan.setStatus("DRAFT");

        // 新建的表单默认登录才能填，限制 1 次，AI 先开着监控模式
        // 这些默认值是产品定的，别随便改，改了测试要来找麻烦
        biaoDan.setAccessMode("LOGIN");
        biaoDan.setSubmitLimit(1);
        biaoDan.setLimitPeriod("TOTAL");
        biaoDan.setQuota(0);
        biaoDan.setAiEnabled(0);
        biaoDan.setAiPolicy("MONITOR");
        biaoDan.setOwnerId(dangQianYongHu.getId());
        biaoDan.setDeptId(dangQianYongHu.getDeptId());
        biaoDan.setCreateBy(dangQianYongHu.getId());
        biaoDan.setCreateTime(xianZai);
        biaoDan.setUpdateTime(xianZai);
        formMapper.insert(biaoDan);

        // 建表单的同时得把第一个版本建出来，不然详情页没东西可看
        FormVersion banBen = new FormVersion();
        banBen.setFormId(biaoDan.getId());
        banBen.setVersionNo(1);
        banBen.setSchemaJson(gouJianMoRenSchema(biaoDan));
        banBen.setFieldCount(0);
        banBen.setChangeLog("创建表单");
        banBen.setStatus("DRAFT");
        banBen.setCreateBy(dangQianYongHu.getId());
        banBen.setCreateTime(xianZai);
        versionMapper.insert(banBen);

        // 回填当前版本，这里得再 update 一次，因为版本 id 是插入后才有的
        biaoDan.setCurrentVersionId(banBen.getId());
        formMapper.updateById(biaoDan);

        jiLuShenJi(AuditActions.FORM_CREATE, biaoDan.getId(),
                Map.of("name", biaoDan.getName(), "code", biaoDan.getCode()));

        return detail(biaoDan.getId());
    }

    @Transactional
    public FormDetailVO update(Long formId, FormUpdateRequest request) {
        FormTemplate biaoDan = findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requireEdit(biaoDan, dangQianYongHu);

        // 下面全是「传了才改」的逻辑，没传的字段保持原样
        // 看着有点啰嗦，但这样前端可以只提交想改的那几项
        if (StringUtils.hasText(request.getName())) {
            biaoDan.setName(request.getName().trim());
        }
        if (request.getDescription() != null) {
            biaoDan.setDescription(request.getDescription());
        }
        if (StringUtils.hasText(request.getAccessMode())) {
            if (!ACCESS_MODES.contains(request.getAccessMode())) {
                throw new BizException(ErrorCode.PARAM_ERROR, "不支持的访问方式");
            }
            biaoDan.setAccessMode(request.getAccessMode());
        }
        if (StringUtils.hasText(request.getAccessPassword())) {
            // 密码不能明文存，这里直接丢给 encoder
            biaoDan.setAccessPasswordHash(passwordEncoder.encode(request.getAccessPassword()));
        }

        // 选了密码访问却没设密码，这表单发出去也没人能填，直接拦住
        if ("PASSWORD".equals(biaoDan.getAccessMode())
                && !StringUtils.hasText(biaoDan.getAccessPasswordHash())) {
            throw new BizException(ErrorCode.PARAM_ERROR, "密码访问方式必须设置访问密码");
        }
        if (request.getSubmitLimit() != null) {
            if (request.getSubmitLimit() < 0) {
                throw new BizException(ErrorCode.PARAM_ERROR, "提交次数不能为负数");
            }
            biaoDan.setSubmitLimit(request.getSubmitLimit());
        }
        if (StringUtils.hasText(request.getLimitPeriod())) {
            if (!LIMIT_PERIODS.contains(request.getLimitPeriod())) {
                throw new BizException(ErrorCode.PARAM_ERROR, "不支持的提交限制周期");
            }
            biaoDan.setLimitPeriod(request.getLimitPeriod());
        }
        if (request.getStartTime() != null) {
            biaoDan.setStartTime(request.getStartTime());
        }
        if (request.getEndTime() != null) {
            biaoDan.setEndTime(request.getEndTime());
        }
        if (request.getQuota() != null) {
            if (request.getQuota() < 0) {
                throw new BizException(ErrorCode.PARAM_ERROR, "回收上限不能为负数");
            }
            biaoDan.setQuota(request.getQuota());
        }
        if (request.getAiEnabled() != null) {
            // 前端传的是 true/false，数据库里存的是 1/0，这里转一下
            biaoDan.setAiEnabled(request.getAiEnabled() ? 1 : 0);
        }
        if (StringUtils.hasText(request.getAiPolicy())) {
            if (!AI_POLICIES.contains(request.getAiPolicy())) {
                throw new BizException(ErrorCode.PARAM_ERROR, "不支持的 AI 策略");
            }
            biaoDan.setAiPolicy(request.getAiPolicy());
        }

        // 开始结束时间得成对校验，只改一个也得检查
        yanZhengShiJianChuangKou(biaoDan.getStartTime(), biaoDan.getEndTime());

        biaoDan.setUpdateTime(LocalDateTime.now());
        formMapper.updateById(biaoDan);

        jiLuShenJi(AuditActions.FORM_UPDATE, formId, Map.of("name", biaoDan.getName()));

        return detail(formId);
    }

    @Transactional
    public void delete(Long formId) {
        FormTemplate biaoDan = findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requireDelete(biaoDan, dangQianYongHu);

        // 逻辑删除，MyBatis-Plus 的 @TableLogic 会自己处理，不用手动改 deleted
        formMapper.deleteById(formId);

        jiLuShenJi(AuditActions.FORM_DELETE, formId, Map.of("name", biaoDan.getName()));
    }

    @Transactional
    public FormDetailVO duplicate(Long formId) {
        FormTemplate yuanBiaoDan = findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requireView(yuanBiaoDan, dangQianYongHu);

        // 复制出来的编码不能跟原来的撞，后面加个随机后缀
        String xinBianMa = shengChengWeiYiFuZhiBianMa(yuanBiaoDan.getCode());
        LocalDateTime xianZai = LocalDateTime.now();

        FormTemplate xinBiaoDan = new FormTemplate();
        xinBiaoDan.setCode(xinBianMa);
        xinBiaoDan.setName(yuanBiaoDan.getName() + "（副本）");
        xinBiaoDan.setDescription(yuanBiaoDan.getDescription());
        xinBiaoDan.setCategoryId(yuanBiaoDan.getCategoryId());
        xinBiaoDan.setStatus("DRAFT");
        xinBiaoDan.setAccessMode(yuanBiaoDan.getAccessMode());
        xinBiaoDan.setSubmitLimit(yuanBiaoDan.getSubmitLimit());
        xinBiaoDan.setLimitPeriod(yuanBiaoDan.getLimitPeriod());

        // 副本的回收额度归零，不然一复制就把原来的额度带过来了，容易出事故
        xinBiaoDan.setQuota(0);
        xinBiaoDan.setAiEnabled(yuanBiaoDan.getAiEnabled());
        xinBiaoDan.setAiPolicy(yuanBiaoDan.getAiPolicy());
        xinBiaoDan.setOwnerId(dangQianYongHu.getId());
        xinBiaoDan.setDeptId(dangQianYongHu.getDeptId());
        xinBiaoDan.setCreateBy(dangQianYongHu.getId());
        xinBiaoDan.setCreateTime(xianZai);
        xinBiaoDan.setUpdateTime(xianZai);
        formMapper.insert(xinBiaoDan);

        // 源表单可能还没草稿，先保证有一份再复制
        FormVersion yuanCaoGao = getOrCreateDraft(yuanBiaoDan);

        FormVersion xinBanBen = new FormVersion();
        xinBanBen.setFormId(xinBiaoDan.getId());
        xinBanBen.setVersionNo(1);

        // schema 里的 formId / formCode 得换成新表单的，不然数据就串了
        xinBanBen.setSchemaJson(yingYongShenFen(yuanCaoGao.getSchemaJson(), xinBiaoDan));
        xinBanBen.setFieldCount(yuanCaoGao.getFieldCount());
        xinBanBen.setChangeLog("复制自表单 " + yuanBiaoDan.getCode());
        xinBanBen.setStatus("DRAFT");
        xinBanBen.setCreateBy(dangQianYongHu.getId());
        xinBanBen.setCreateTime(xianZai);
        versionMapper.insert(xinBanBen);

        xinBiaoDan.setCurrentVersionId(xinBanBen.getId());
        formMapper.updateById(xinBiaoDan);

        jiLuShenJi(AuditActions.FORM_CREATE, xinBiaoDan.getId(),
                Map.of("duplicatedFrom", yuanBiaoDan.getId()));

        return detail(xinBiaoDan.getId());
    }

    public FormSchemaVO getSchema(Long formId) {
        FormTemplate biaoDan = findForm(formId);
        accessService.requireView(biaoDan, CurrentUserHolder.get());

        FormVersion caoGao = getOrCreateDraft(biaoDan);

        FormSchemaVO jieGuo = new FormSchemaVO();
        jieGuo.setRevision(revision(biaoDan));
        jieGuo.setVersionId(caoGao.getId());
        jieGuo.setVersionNo(caoGao.getVersionNo());
        jieGuo.setSchema(JsonUtils.readTree(caoGao.getSchemaJson()));
        jieGuo.setUpdateTime(biaoDan.getUpdateTime());
        return jieGuo;
    }

    @Transactional
    public Map<String, Object> saveSchema(Long formId, SaveSchemaRequest request) {
        FormTemplate biaoDan = findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requireEdit(biaoDan, dangQianYongHu);

        if (request.getSchema() == null) {
            throw new BizException(ErrorCode.PARAM_ERROR, "Schema 不能为空");
        }

        // 乐观锁那套：前端带着上次的 revision 来，对不上说明别人已经改过了
        long dangQianXiuDingHao = revision(biaoDan);
        if (request.getRevision() != null && request.getRevision() != dangQianXiuDingHao) {
            throw new BizException(ErrorCode.CONFLICT, "表单已被其他窗口修改，请刷新后重试",
                    Map.of("currentRevision", dangQianXiuDingHao));
        }

        // 先把 formId、formCode 这些身份信息刷成当前表单的，防止前端乱传
        String schemaWenBen = yingYongShenFen(JsonUtils.toJson(request.getSchema()), biaoDan);

        // 校验器只收集错误不抛异常，所以这里要自己判断一下
        List<SchemaError> cuoWuLieBiao = schemaValidator.validate(schemaWenBen);
        if (!cuoWuLieBiao.isEmpty()) {
            throw new BizException(ErrorCode.FORM_VALIDATION_FAILED, "Schema 校验未通过",
                    Map.of("errors", cuoWuLieBiao));
        }

        FormVersion caoGao = getOrCreateDraft(biaoDan);
        caoGao.setSchemaJson(schemaWenBen);
        caoGao.setFieldCount(schemaValidator.countDataFields(schemaWenBen));
        caoGao.setChangeLog(jieDuanWenBen(request.getChangeLog(), 1024));
        versionMapper.updateById(caoGao);

        // 表单的更新时间要跟着动，revision 就是靠它算出来的
        biaoDan.setUpdateTime(LocalDateTime.now());
        formMapper.updateById(biaoDan);

        jiLuShenJi(AuditActions.FORM_UPDATE, formId, Map.of("versionNo", caoGao.getVersionNo()));

        return Map.of(
                "revision", revision(biaoDan),
                "versionId", caoGao.getId(),
                "versionNo", caoGao.getVersionNo()
        );
    }

    public Map<String, Object> validatePublish(Long formId) {
        FormTemplate biaoDan = findForm(formId);
        accessService.requireEdit(biaoDan, CurrentUserHolder.get());

        FormVersion caoGao = getOrCreateDraft(biaoDan);
        List<SchemaError> cuoWuLieBiao =
                new ArrayList<>(schemaValidator.validateForPublish(caoGao.getSchemaJson()));

        // 密码访问是个特殊项，schema 校验管不到，只能在这儿补一刀
        if ("PASSWORD".equals(biaoDan.getAccessMode())
                && !StringUtils.hasText(biaoDan.getAccessPasswordHash())) {
            cuoWuLieBiao.add(new SchemaError("accessMode", "密码访问方式必须设置访问密码"));
        }

        // 时间窗口不合法也直接抛，不用加到错误列表里
        yanZhengShiJianChuangKou(biaoDan.getStartTime(), biaoDan.getEndTime());

        return Map.of("valid", cuoWuLieBiao.isEmpty(), "errors", cuoWuLieBiao);
    }

    @Transactional
    public Map<String, Object> publish(Long formId, PublishRequest request) {
        FormTemplate biaoDan = findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requirePublish(biaoDan, dangQianYongHu);

        FormVersion caoGao = getOrCreateDraft(biaoDan);

        // 发布前必须过一遍严格校验，有问题就别放出去
        List<SchemaError> cuoWuLieBiao =
                new ArrayList<>(schemaValidator.validateForPublish(caoGao.getSchemaJson()));
        if (!cuoWuLieBiao.isEmpty()) {
            throw new BizException(ErrorCode.PUBLISH_VALIDATION_FAILED, "发布校验未通过",
                    Map.of("errors", cuoWuLieBiao));
        }

        // 发布时传了就用传的，没传就沿用表单原来的配置
        String fangWenFangShi;
        if (StringUtils.hasText(request.getAccessMode())) {
            fangWenFangShi = request.getAccessMode();
        } else {
            fangWenFangShi = biaoDan.getAccessMode();
        }
        if (!ACCESS_MODES.contains(fangWenFangShi)) {
            throw new BizException(ErrorCode.PARAM_ERROR, "不支持的访问方式");
        }

        String miMaHash = biaoDan.getAccessPasswordHash();
        if (StringUtils.hasText(request.getAccessPassword())) {
            miMaHash = passwordEncoder.encode(request.getAccessPassword());
        }
        if ("PASSWORD".equals(fangWenFangShi) && !StringUtils.hasText(miMaHash)) {
            throw new BizException(ErrorCode.PARAM_ERROR, "密码访问方式必须设置访问密码");
        }

        LocalDateTime kaiShiShiJian;
        if (request.getStartTime() != null) {
            kaiShiShiJian = request.getStartTime();
        } else {
            kaiShiShiJian = biaoDan.getStartTime();
        }

        LocalDateTime jieShuShiJian;
        if (request.getEndTime() != null) {
            jieShuShiJian = request.getEndTime();
        } else {
            jieShuShiJian = biaoDan.getEndTime();
        }
        yanZhengShiJianChuangKou(kaiShiShiJian, jieShuShiJian);

        // quota 为空的时候按 0 处理，0 表示不限
        int huiShouShangXian;
        if (request.getQuota() != null) {
            huiShouShangXian = request.getQuota();
        } else {
            if (biaoDan.getQuota() == null) {
                huiShouShangXian = 0;
            } else {
                huiShouShangXian = biaoDan.getQuota();
            }
        }
        if (huiShouShangXian < 0) {
            throw new BizException(ErrorCode.PARAM_ERROR, "回收上限不能为负数");
        }

        if (StringUtils.hasText(request.getAiPolicy())
                && !AI_POLICIES.contains(request.getAiPolicy())) {
            throw new BizException(ErrorCode.PARAM_ERROR, "不支持的 AI 策略");
        }

        LocalDateTime xianZai = LocalDateTime.now();

        // 当前草稿直接转正
        caoGao.setStatus("PUBLISHED");
        caoGao.setPublishedBy(dangQianYongHu.getId());
        caoGao.setPublishedTime(xianZai);
        if (StringUtils.hasText(request.getChangeLog())) {
            caoGao.setChangeLog(jieDuanWenBen(request.getChangeLog(), 1024));
        }
        versionMapper.updateById(caoGao);

        // 表单主表上的状态、版本、访问配置一起更新
        biaoDan.setStatus("PUBLISHED");
        biaoDan.setCurrentVersionId(caoGao.getId());
        biaoDan.setPublishedTime(xianZai);
        biaoDan.setAccessMode(fangWenFangShi);
        biaoDan.setAccessPasswordHash(miMaHash);
        biaoDan.setStartTime(kaiShiShiJian);
        biaoDan.setEndTime(jieShuShiJian);
        biaoDan.setQuota(huiShouShangXian);
        if (request.getAiEnabled() != null) {
            biaoDan.setAiEnabled(request.getAiEnabled() ? 1 : 0);
        }
        if (StringUtils.hasText(request.getAiPolicy())) {
            biaoDan.setAiPolicy(request.getAiPolicy());
        }
        biaoDan.setUpdateTime(xianZai);
        formMapper.updateById(biaoDan);

        // 发布完马上再建一个新草稿，不然后面想改就没地方改了
        // 这个设计一开始我觉得挺怪，用久了发现还真离不开
        FormVersion xiaYiGeCaoGao = new FormVersion();
        xiaYiGeCaoGao.setFormId(biaoDan.getId());
        xiaYiGeCaoGao.setVersionNo(caoGao.getVersionNo() + 1);
        xiaYiGeCaoGao.setSchemaJson(caoGao.getSchemaJson());
        xiaYiGeCaoGao.setFieldCount(caoGao.getFieldCount());
        xiaYiGeCaoGao.setChangeLog("发布后自动创建的新草稿");
        xiaYiGeCaoGao.setStatus("DRAFT");
        xiaYiGeCaoGao.setCreateBy(dangQianYongHu.getId());
        xiaYiGeCaoGao.setCreateTime(xianZai);
        versionMapper.insert(xiaYiGeCaoGao);

        jiLuShenJi(AuditActions.FORM_PUBLISH, formId,
                Map.of("versionNo", caoGao.getVersionNo(), "accessMode", fangWenFangShi));

        return Map.of(
                "versionId", caoGao.getId(),
                "versionNo", caoGao.getVersionNo(),
                "status", "PUBLISHED",
                "publishedTime", xianZai,
                "nextDraftVersionId", xiaYiGeCaoGao.getId()
        );
    }

    @Transactional
    public void pause(Long formId) {
        gaiBianZhuangTai(formId, "PUBLISHED", "PAUSED", AuditActions.FORM_PAUSE);
    }

    @Transactional
    public void resume(Long formId) {
        gaiBianZhuangTai(formId, "PAUSED", "PUBLISHED", AuditActions.FORM_PUBLISH);
    }

    @Transactional
    public void archive(Long formId) {
        FormTemplate biaoDan = findForm(formId);
        accessService.requirePublish(biaoDan, CurrentUserHolder.get());

        // 已经是归档状态就直接返回，重复点也不报错，前端体验好一点
        if ("ARCHIVED".equals(biaoDan.getStatus())) {
            return;
        }

        biaoDan.setStatus("ARCHIVED");
        biaoDan.setUpdateTime(LocalDateTime.now());
        formMapper.updateById(biaoDan);

        jiLuShenJi(AuditActions.FORM_ARCHIVE, formId, Map.of("from", "PUBLISHED"));
    }

    public List<FormVersionVO> versions(Long formId) {
        FormTemplate biaoDan = findForm(formId);
        accessService.requireView(biaoDan, CurrentUserHolder.get());

        LambdaQueryWrapper<FormVersion> chaXun = new LambdaQueryWrapper<>();
        chaXun.eq(FormVersion::getFormId, formId);
        chaXun.orderByDesc(FormVersion::getVersionNo);
        List<FormVersion> banBenLieBiao = versionMapper.selectList(chaXun);

        List<FormVersionVO> jieGuo = new ArrayList<>();
        for (FormVersion banBen : banBenLieBiao) {
            FormVersionVO vo = new FormVersionVO();
            vo.setId(banBen.getId());
            vo.setFormId(banBen.getFormId());
            vo.setVersionNo(banBen.getVersionNo());
            vo.setFieldCount(banBen.getFieldCount());
            vo.setChangeLog(banBen.getChangeLog());
            vo.setStatus(banBen.getStatus());
            vo.setPublishedBy(banBen.getPublishedBy());
            vo.setPublishedTime(banBen.getPublishedTime());
            vo.setCreateBy(banBen.getCreateBy());
            vo.setCreateTime(banBen.getCreateTime());
            jieGuo.add(vo);
        }
        return jieGuo;
    }

    public Map<String, Object> versionDetail(Long formId, Long versionId) {
        FormTemplate biaoDan = findForm(formId);
        accessService.requireView(biaoDan, CurrentUserHolder.get());

        FormVersion banBen = findVersion(formId, versionId);

        // 这里故意用 LinkedHashMap，返回的字段顺序稳定一点，前端看着舒服
        Map<String, Object> jieGuo = new LinkedHashMap<>();
        jieGuo.put("id", banBen.getId());
        jieGuo.put("formId", banBen.getFormId());
        jieGuo.put("versionNo", banBen.getVersionNo());
        jieGuo.put("status", banBen.getStatus());
        jieGuo.put("fieldCount", banBen.getFieldCount());
        jieGuo.put("changeLog", banBen.getChangeLog());
        jieGuo.put("publishedTime", banBen.getPublishedTime());
        jieGuo.put("createTime", banBen.getCreateTime());
        jieGuo.put("schema", JsonUtils.readTree(banBen.getSchemaJson()));
        return jieGuo;
    }

    public Map<String, Object> diff(Long formId, Long fromVersionId, Long toVersionId) {
        FormTemplate biaoDan = findForm(formId);
        accessService.requireView(biaoDan, CurrentUserHolder.get());

        // from 没传就默认拿当前草稿，to 没传就默认拿当前发布版本
        FormVersion qiDianBanBen;
        if (fromVersionId == null) {
            qiDianBanBen = getOrCreateDraft(biaoDan);
        } else {
            qiDianBanBen = findVersion(formId, fromVersionId);
        }

        FormVersion zhongDianBanBen;
        if (toVersionId == null) {
            if (biaoDan.getCurrentVersionId() == null) {
                zhongDianBanBen = qiDianBanBen;
            } else {
                zhongDianBanBen = findVersion(formId, biaoDan.getCurrentVersionId());
            }
        } else {
            zhongDianBanBen = findVersion(formId, toVersionId);
        }

        Map<String, FieldSchema> qiDianZiDuan = ziDuanMap(qiDianBanBen.getSchemaJson());
        Map<String, FieldSchema> zhongDianZiDuan = ziDuanMap(zhongDianBanBen.getSchemaJson());

        List<String> xinZeng = new ArrayList<>();
        List<String> shanChu = new ArrayList<>();
        List<Map<String, Object>> xiuGai = new ArrayList<>();

        // 新版本里有、老版本里没有的，就是新增
        for (String ziDuanKey : zhongDianZiDuan.keySet()) {
            if (!qiDianZiDuan.containsKey(ziDuanKey)) {
                xinZeng.add(ziDuanKey);
            }
        }

        // 老版本里有、新版本里没有的，就是删除
        // 两边都有的再比一下 label 和 type，变了就算修改
        for (String ziDuanKey : qiDianZiDuan.keySet()) {
            if (!zhongDianZiDuan.containsKey(ziDuanKey)) {
                shanChu.add(ziDuanKey);
            } else {
                FieldSchema laoZiDuan = qiDianZiDuan.get(ziDuanKey);
                FieldSchema xinZiDuan = zhongDianZiDuan.get(ziDuanKey);

                boolean biaoTiBianLe = !java.util.Objects.equals(laoZiDuan.getLabel(), xinZiDuan.getLabel());
                boolean leiXingBianLe = !java.util.Objects.equals(laoZiDuan.getType(), xinZiDuan.getType());

                if (biaoTiBianLe || leiXingBianLe) {
                    // 空值统一转成空字符串，前端不用再判 null
                    String laoBiaoTi = laoZiDuan.getLabel() == null ? "" : laoZiDuan.getLabel();
                    String xinBiaoTi = xinZiDuan.getLabel() == null ? "" : xinZiDuan.getLabel();
                    String laoLeiXing = laoZiDuan.getType() == null ? "" : laoZiDuan.getType();
                    String xinLeiXing = xinZiDuan.getType() == null ? "" : xinZiDuan.getType();

                    xiuGai.add(Map.of("key", ziDuanKey,
                            "fromLabel", laoBiaoTi,
                            "toLabel", xinBiaoTi,
                            "fromType", laoLeiXing,
                            "toType", xinLeiXing));
                }
            }
        }

        Map<String, Object> jieGuo = new LinkedHashMap<>();
        jieGuo.put("fromVersion", Map.of("id", qiDianBanBen.getId(),
                "versionNo", qiDianBanBen.getVersionNo()));
        jieGuo.put("toVersion", Map.of("id", zhongDianBanBen.getId(),
                "versionNo", zhongDianBanBen.getVersionNo()));
        jieGuo.put("added", xinZeng);
        jieGuo.put("removed", shanChu);
        jieGuo.put("modified", xiuGai);
        return jieGuo;
    }

    @Transactional
    public Map<String, Object> rollback(Long formId, Long versionId) {
        FormTemplate biaoDan = findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requireEdit(biaoDan, dangQianYongHu);

        FormVersion muBiaoBanBen = findVersion(formId, versionId);
        FormVersion caoGao = getOrCreateDraft(biaoDan);

        // 当前草稿就是要回滚到的版本，那就没必要折腾了
        if (caoGao.getId().equals(muBiaoBanBen.getId())) {
            throw new BizException(ErrorCode.PARAM_ERROR, "当前草稿已是该版本");
        }

        // 回滚也是把内容拷进草稿，历史版本本身不动，这样才安全
        caoGao.setSchemaJson(yingYongShenFen(muBiaoBanBen.getSchemaJson(), biaoDan));
        caoGao.setFieldCount(muBiaoBanBen.getFieldCount());
        caoGao.setChangeLog("回滚自版本 V" + muBiaoBanBen.getVersionNo());
        versionMapper.updateById(caoGao);

        biaoDan.setUpdateTime(LocalDateTime.now());
        formMapper.updateById(biaoDan);

        jiLuShenJi(AuditActions.FORM_UPDATE, formId,
                Map.of("rollbackFrom", muBiaoBanBen.getVersionNo()));

        return Map.of("revision", revision(biaoDan),
                "versionId", caoGao.getId(),
                "versionNo", caoGao.getVersionNo());
    }

    public FormTemplate findForm(Long formId) {
        FormTemplate biaoDan = formMapper.selectById(formId);
        if (biaoDan == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "表单不存在");
        }
        return biaoDan;
    }

    public FormTemplate findByCode(String code) {
        LambdaQueryWrapper<FormTemplate> chaXun = new LambdaQueryWrapper<>();
        chaXun.eq(FormTemplate::getCode, code);
        FormTemplate biaoDan = formMapper.selectOne(chaXun);
        if (biaoDan == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "表单不存在");
        }
        return biaoDan;
    }

    public FormVersion getPublishedVersion(FormTemplate form) {
        if (form.getCurrentVersionId() == null) {
            throw new BizException(ErrorCode.FORM_CLOSED, "表单尚未发布");
        }

        FormVersion banBen = versionMapper.selectById(form.getCurrentVersionId());

        // 版本可能被删了，或者状态不对，这两种情况都当成没发布
        if (banBen == null || !"PUBLISHED".equals(banBen.getStatus())) {
            throw new BizException(ErrorCode.FORM_CLOSED, "表单尚未发布或已下线");
        }
        return banBen;
    }

    public FormVersion getOrCreateDraft(FormTemplate form) {
        // 先找最新的草稿，正常情况下只会有一条
        LambdaQueryWrapper<FormVersion> chaXun = new LambdaQueryWrapper<>();
        chaXun.eq(FormVersion::getFormId, form.getId());
        chaXun.eq(FormVersion::getStatus, "DRAFT");
        chaXun.orderByDesc(FormVersion::getVersionNo);
        chaXun.last("LIMIT 1");
        FormVersion caoGao = versionMapper.selectOne(chaXun);
        if (caoGao != null) {
            return caoGao;
        }

        // 没有就现建一个
        // 这里要防并发：两个人同时进来可能都发现没有草稿，然后同时插
        // 所以给 form_id + status 加了唯一索引，插失败的那个再查一次就行了
        try {
            LocalDateTime xianZai = LocalDateTime.now();

            FormVersion xinCaoGao = new FormVersion();
            xinCaoGao.setFormId(form.getId());
            xinCaoGao.setVersionNo(quZuiDaBanBenHao(form.getId()) + 1);

            // 草稿要继承当前版本的字段。以前这里直接给个默认空壳，
            // 结果是已发布的表单点开设计器一看画布全空，字段全丢了。
            FormVersion dangQianBanBen = null;
            if (form.getCurrentVersionId() != null) {
                dangQianBanBen = versionMapper.selectById(form.getCurrentVersionId());
            }
            if (dangQianBanBen != null && dangQianBanBen.getSchemaJson() != null) {
                xinCaoGao.setSchemaJson(yingYongShenFen(dangQianBanBen.getSchemaJson(), form));
                xinCaoGao.setFieldCount(dangQianBanBen.getFieldCount());
            } else {
                xinCaoGao.setSchemaJson(gouJianMoRenSchema(form));
                xinCaoGao.setFieldCount(0);
            }
            xinCaoGao.setChangeLog("自动创建草稿");
            xinCaoGao.setStatus("DRAFT");
            xinCaoGao.setCreateBy(CurrentUserHolder.userIdOrNull());
            xinCaoGao.setCreateTime(xianZai);
            versionMapper.insert(xinCaoGao);
            return xinCaoGao;
        } catch (Exception ex) {
            // 撞唯一约束了（SQLite 抛的是 SQLITE_CONSTRAINT，不一定是 Spring 的
            // DuplicateKeyException，所以这里放宽成 Exception），说明别人刚插进去，
            // 再查一次拿他的；查不到说明不是并发问题，原样抛出去
            LambdaQueryWrapper<FormVersion> zaiChaXun = new LambdaQueryWrapper<>();
            zaiChaXun.eq(FormVersion::getFormId, form.getId());
            zaiChaXun.eq(FormVersion::getStatus, "DRAFT");
            zaiChaXun.orderByDesc(FormVersion::getVersionNo);
            zaiChaXun.last("LIMIT 1");
            FormVersion chongChaJieGuo = versionMapper.selectOne(zaiChaXun);
            if (chongChaJieGuo != null) {
                return chongChaJieGuo;
            }
            throw ex;
        }
    }

    public long revision(FormTemplate form) {
        // 用更新时间戳当版本号，简单粗暴，但够用
        // 时间空的就当 0，省得 NPE
        if (form.getUpdateTime() == null) {
            return 0L;
        }
        return form.getUpdateTime().atZone(ZONE).toInstant().toEpochMilli();
    }

    private void gaiBianZhuangTai(Long formId, String expected, String target, String action) {
        FormTemplate biaoDan = findForm(formId);
        accessService.requirePublish(biaoDan, CurrentUserHolder.get());

        // 已经是目标状态了，直接返回，别重复写库
        if (target.equals(biaoDan.getStatus())) {
            return;
        }

        // 状态不对就别硬改，不然可能把草稿直接改成已发布
        if (!expected.equals(biaoDan.getStatus())) {
            throw new BizException(ErrorCode.CONFLICT, "当前状态不允许该操作");
        }

        biaoDan.setStatus(target);
        biaoDan.setUpdateTime(LocalDateTime.now());
        formMapper.updateById(biaoDan);

        jiLuShenJi(action, formId, Map.of("from", expected, "to", target));
    }

    public FormVersion findVersion(Long formId, Long versionId) {
        FormVersion banBen = versionMapper.selectById(versionId);

        // 版本得存在，而且必须属于这个表单，不然就是越权查别人的版本
        if (banBen == null || !formId.equals(banBen.getFormId())) {
            throw new BizException(ErrorCode.NOT_FOUND, "版本不存在");
        }
        return banBen;
    }

    private int quZuiDaBanBenHao(Long formId) {
        LambdaQueryWrapper<FormVersion> chaXun = new LambdaQueryWrapper<>();
        chaXun.eq(FormVersion::getFormId, formId);
        chaXun.orderByDesc(FormVersion::getVersionNo);
        chaXun.last("LIMIT 1");
        FormVersion zuiHouYiGe = versionMapper.selectOne(chaXun);

        if (zuiHouYiGe == null) {
            return 0;
        }
        return zuiHouYiGe.getVersionNo();
    }

    private String gouJianMoRenSchema(FormTemplate form) {
        // 新表单总得有个能看的骨架，不然前端打开就是一片空白
        ObjectNode gen = JsonUtils.MAPPER.createObjectNode();
        gen.put("schemaVersion", "1.0");
        gen.put("formId", form.getId());
        gen.put("formCode", form.getCode());
        gen.put("title", form.getName());

        if (form.getDescription() != null) {
            gen.put("description", form.getDescription());
        }

        // 布局这块先给一套默认值，用户想调再去设计器里调
        ObjectNode buJu = gen.putObject("layout");
        buJu.put("labelWidth", 120);
        buJu.put("labelPosition", "right");
        buJu.put("columns", 2);

        ObjectNode sheZhi = gen.putObject("settings");
        sheZhi.put("submitText", "提交");
        sheZhi.put("showProgress", true);
        sheZhi.put("allowDraft", true);
        sheZhi.put("allowAnonymous", "ANONYMOUS".equals(form.getAccessMode()));
        sheZhi.put("messageAfterSubmit", "提交成功，感谢配合");

        // 字段先给个空数组，不然前端遍历的时候会报错
        gen.putArray("fields");

        return JsonUtils.toJson(gen);
    }

    private String yingYongShenFen(String schemaJson, FormTemplate form) {
        // schema 里带着表单身份信息，复制、回滚、保存的时候都得刷一遍
        JsonNode jieDian = JsonUtils.readTree(schemaJson);

        ObjectNode duiXiang;
        if (jieDian.isObject()) {
            duiXiang = ((ObjectNode) jieDian).deepCopy();
        } else {
            // 传进来的不是对象就干脆重建一个空的，后面再把必要字段塞进去
            duiXiang = JsonUtils.MAPPER.createObjectNode();
        }

        duiXiang.put("formId", form.getId());
        duiXiang.put("formCode", form.getCode());

        // 标题前端可能自己改过，有值就尊重前端的，没有才用表单名兜底
        if (!duiXiang.hasNonNull("title") || duiXiang.get("title").asText().isBlank()) {
            duiXiang.put("title", form.getName());
        }

        return JsonUtils.toJson(duiXiang);
    }

    private Map<String, FieldSchema> ziDuanMap(String schemaJson) {
        FormSchema schema = JsonUtils.fromJson(schemaJson, FormSchema.class);
        if (schema == null) {
            return Collections.emptyMap();
        }
        return schemaValidator.fieldMap(schema);
    }

    private boolean shiFouNengKanQuanBu(CurrentUser user) {
        // 超管和表单管理员不用看数据范围，其他人都得按规则来
        if (user.isSuperAdmin()) {
            return true;
        }
        return user.hasRole("FORM_ADMIN");
    }

    private List<Long> quAclBiaoDanIds(CurrentUser user) {
        // 只查没过期的授权，过期的就当没授权
        LambdaQueryWrapper<FormPermission> chaXun = new LambdaQueryWrapper<>();
        chaXun.and(w -> w.isNull(FormPermission::getExpireTime)
                .or().gt(FormPermission::getExpireTime, LocalDateTime.now()));
        List<FormPermission> shouQuanLieBiao = permissionMapper.selectList(chaXun);

        Set<Long> biaoDanIds = new LinkedHashSet<>();

        for (FormPermission shouQuan : shouQuanLieBiao) {
            boolean piPei = false;

            // 这里用老式 switch，主要是看得清楚，每个分支干啥一目了然
            switch (shouQuan.getPrincipalType()) {
                case "USER":
                    piPei = shouQuan.getPrincipalId().equals(user.getId());
                    break;
                case "ROLE":
                    if (user.getRoleIds() != null
                            && user.getRoleIds().contains(shouQuan.getPrincipalId())) {
                        piPei = true;
                    }
                    break;
                case "DEPT":
                    if (shouQuan.getPrincipalId().equals(user.getDeptId())) {
                        piPei = true;
                    }
                    break;
                default:
                    piPei = false;
                    break;
            }

            if (!piPei) {
                continue;
            }

            // 权限是个 JSON 数组，得反序列化出来再看
            List<String> quanXianMa = JsonUtils.fromJson(shouQuan.getPermissions(),
                    new com.fasterxml.jackson.core.type.TypeReference<>() {
                    });

            if (quanXianMa == null) {
                continue;
            }

            // 星号是全部权限，或者明确给了 form:view 也算
            if (quanXianMa.contains("*") || quanXianMa.contains("form:view")) {
                biaoDanIds.add(shouQuan.getFormId());
            }
        }

        return new ArrayList<>(biaoDanIds);
    }

    private List<Long> quBuMenZiShu(Long deptId) {
        if (deptId == null) {
            return List.of();
        }

        SysDept benBuMen = deptMapper.selectById(deptId);
        if (benBuMen == null || !StringUtils.hasText(benBuMen.getPath())) {
            // 部门不存在或者没配 path，那就只能看自己这一个部门
            return List.of(deptId);
        }

        // path 是类似 /1/2/3/ 这种，likeRight 就能把整棵子树捞出来
        LambdaQueryWrapper<SysDept> chaXun = new LambdaQueryWrapper<>();
        chaXun.likeRight(SysDept::getPath, benBuMen.getPath());
        List<SysDept> buMenLieBiao = deptMapper.selectList(chaXun);

        List<Long> jieGuo = new ArrayList<>();
        for (SysDept buMen : buMenLieBiao) {
            jieGuo.add(buMen.getId());
        }

        if (jieGuo.isEmpty()) {
            return List.of(deptId);
        }
        return jieGuo;
    }

    private List<FormListItemVO> zhuanLieBiaoXiang(List<FormTemplate> forms) {
        List<FormListItemVO> jieGuo = new ArrayList<>();
        if (forms == null || forms.isEmpty()) {
            return jieGuo;
        }

        // 先把所有 owner、dept 的 id 收集起来，后面批量查，别在循环里一条条查
        // 之前图省事在循环里查过，列表一长慢得跟蜗牛一样
        Set<Long> suoYouRenIds = new HashSet<>();
        Set<Long> buMenIds = new HashSet<>();
        List<Long> biaoDanIds = new ArrayList<>();

        for (FormTemplate biaoDan : forms) {
            suoYouRenIds.add(biaoDan.getOwnerId());
            buMenIds.add(biaoDan.getDeptId());
            biaoDanIds.add(biaoDan.getId());
        }

        Map<Long, String> suoYouRenMap = new HashMap<>();
        for (SysUser yongHu : userMapper.selectBatchIds(suoYouRenIds)) {
            suoYouRenMap.put(yongHu.getId(), yongHu.getRealName());
        }

        Map<Long, String> buMenMap = new HashMap<>();
        for (SysDept buMen : deptMapper.selectBatchIds(buMenIds)) {
            buMenMap.put(buMen.getId(), buMen.getName());
        }

        // 提交数一次性 group by 查出来，别每个表单单独 count
        Map<Long, Long> tiJiaoShuMap = tongJiTiJiaoShuPiLiang(biaoDanIds);

        for (FormTemplate biaoDan : forms) {
            FormListItemVO vo = new FormListItemVO();

            String suoYouRen = suoYouRenMap.get(biaoDan.getOwnerId());
            String buMenMing = buMenMap.get(biaoDan.getDeptId());
            long tiJiaoShu = tiJiaoShuMap.getOrDefault(biaoDan.getId(), 0L);

            tianChongLieBiaoXiang(vo, biaoDan, suoYouRen, buMenMing, tiJiaoShu);
            jieGuo.add(vo);
        }

        return jieGuo;
    }

    private void tianChongLieBiaoXiang(FormListItemVO vo, FormTemplate form, String ownerName,
                                       String deptName, long submissionCount) {
        // 字段有点多，一个个塞，别嫌烦
        vo.setId(form.getId());
        vo.setCode(form.getCode());
        vo.setName(form.getName());
        vo.setDescription(form.getDescription());
        vo.setStatus(form.getStatus());
        vo.setAccessMode(form.getAccessMode());
        vo.setCurrentVersionId(form.getCurrentVersionId());
        vo.setOwnerId(form.getOwnerId());
        vo.setOwnerName(ownerName);
        vo.setDeptId(form.getDeptId());
        vo.setDeptName(deptName);
        vo.setSubmissionCount(submissionCount);
        vo.setAiEnabled(form.getAiEnabled());
        vo.setAiPolicy(form.getAiPolicy());
        vo.setPublishedTime(form.getPublishedTime());
        vo.setCreateTime(form.getCreateTime());
        vo.setUpdateTime(form.getUpdateTime());
        vo.setRevision(revision(form));
    }

    private String quSuoYouRenMing(Long ownerId) {
        SysUser yongHu = userMapper.selectById(ownerId);
        if (yongHu == null) {
            return null;
        }
        return yongHu.getRealName();
    }

    private String quBuMenMing(Long deptId) {
        SysDept buMen = deptMapper.selectById(deptId);
        if (buMen == null) {
            return null;
        }
        return buMen.getName();
    }

    private long tongJiTiJiaoShu(Long formId) {
        // 这里直接写 SQL 了，简单直接，反正就一个 count
        Long shuLiang = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM form_submission WHERE form_id = ? AND deleted = 0",
                Long.class, formId);

        if (shuLiang == null) {
            return 0L;
        }
        return shuLiang;
    }

    private Map<Long, Long> tongJiTiJiaoShuPiLiang(List<Long> formIds) {
        Map<Long, Long> jieGuo = new HashMap<>();
        if (formIds == null || formIds.isEmpty()) {
            return jieGuo;
        }

        // in 里面有几个参数就拼几个问号，别直接把 id 拼进 SQL，会出事的
        String zhanWeiFu = String.join(",", Collections.nCopies(formIds.size(), "?"));
        String sql = "SELECT form_id, COUNT(*) AS cnt FROM form_submission " +
                "WHERE deleted = 0 AND form_id IN (" + zhanWeiFu + ") GROUP BY form_id";

        List<Map<String, Object>> hangLieBiao = jdbcTemplate.queryForList(sql, formIds.toArray());

        for (Map<String, Object> hang : hangLieBiao) {
            Object idDuiXiang = hang.get("form_id");
            Object shuLiangDuiXiang = hang.get("cnt");

            // 驱动返回的类型不一定，先判断是不是数字再转，别硬转
            if (idDuiXiang instanceof Number) {
                if (shuLiangDuiXiang instanceof Number) {
                    Number idShu = (Number) idDuiXiang;
                    Number shuLiangShu = (Number) shuLiangDuiXiang;
                    jieGuo.put(idShu.longValue(), shuLiangShu.longValue());
                }
            }
        }

        return jieGuo;
    }

    private String guiFanHuaBianMa(String code) {
        // 没传编码就按时间戳生成一个，至少能保证不重复
        if (!StringUtils.hasText(code)) {
            return "FORM_" + System.currentTimeMillis();
        }

        String guiFanBianMa = code.trim().toUpperCase();

        // 只允许大写字母开头，后面跟大写字母、数字、下划线，长度 2~32
        if (!guiFanBianMa.matches("^[A-Z][A-Z0-9_]{1,31}$")) {
            throw new BizException(ErrorCode.PARAM_ERROR,
                    "表单编码只能由大写字母、数字、下划线组成，以字母开头，长度 2~32");
        }

        return guiFanBianMa;
    }

    private boolean bianMaShiFouCunZai(String code) {
        // 用 count 比 selectOne 稳一点，至少不会因为多条数据抛异常
        Long shuLiang = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM form_template WHERE code = ?", Long.class, code);

        if (shuLiang == null) {
            return false;
        }
        return shuLiang > 0;
    }

    private String shengChengWeiYiFuZhiBianMa(String sourceCode) {
        // 最多试 20 次，再不行就认命吧，说明这编码是真抢手
        for (int i = 0; i < 20; i++) {
            String qianZhui;
            if (sourceCode.length() > 22) {
                qianZhui = sourceCode.substring(0, 22);
            } else {
                qianZhui = sourceCode;
            }

            // 1000~9999 的随机数，撞了下次再试
            int suiJiShu = (int) (Math.random() * 9000 + 1000);
            String houXuanBianMa = qianZhui + "_COPY" + suiJiShu;

            if (!bianMaShiFouCunZai(houXuanBianMa)) {
                return houXuanBianMa;
            }
        }

        throw new BizException(ErrorCode.CONFLICT, "无法生成唯一的表单编码");
    }

    private void yanZhengShiJianChuangKou(LocalDateTime start, LocalDateTime end) {
        // 两个都有值才需要比，只有一个的话没法判断
        if (start != null && end != null && start.isAfter(end)) {
            throw new BizException(ErrorCode.PARAM_ERROR, "开始时间不能晚于结束时间");
        }
    }

    private String jieDuanWenBen(String value, int max) {
        if (value == null) {
            return null;
        }

        // 没超长就原样返回，超了才截，省得白白生成新字符串
        if (value.length() <= max) {
            return value;
        }
        return value.substring(0, max);
    }

    private void jiLuShenJi(String action, Long formId, Object detail) {
        // 审计事件统一在这儿发，别每个方法自己拼一遍，容易漏字段
        CurrentUser dangQianYongHu = CurrentUserHolder.getOrNull();

        AuditEvent shiJian = AuditEvent.builder()
                .traceId(TraceContext.getTraceId())
                .userId(dangQianYongHu == null ? null : dangQianYongHu.getId())
                .userName(dangQianYongHu == null ? null : dangQianYongHu.getUsername())
                .action(action)
                .resourceType("FORM")
                .resourceId(String.valueOf(formId))
                .detail(detail)
                .result("SUCCESS")
                .build();

        eventPublisher.publishEvent(shiJian);
    }
}
