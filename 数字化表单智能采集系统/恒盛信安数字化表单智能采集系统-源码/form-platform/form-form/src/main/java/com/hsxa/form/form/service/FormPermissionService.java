package com.hsxa.form.form.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.fasterxml.jackson.core.type.TypeReference;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.audit.AuditActions;
import com.hsxa.form.common.audit.AuditEvent;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.common.trace.TraceContext;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.form.entity.FormPermission;
import com.hsxa.form.form.entity.FormTemplate;
import com.hsxa.form.form.mapper.FormPermissionMapper;
import com.hsxa.form.form.model.FormPermissionItem;
import com.hsxa.form.form.model.FormPermissionSaveRequest;
import com.hsxa.form.form.model.FormPermissionVO;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.security.entity.SysDept;
import com.hsxa.form.security.entity.SysRole;
import com.hsxa.form.security.entity.SysRolePermission;
import com.hsxa.form.security.entity.SysUser;
import com.hsxa.form.security.mapper.SysDeptMapper;
import com.hsxa.form.security.mapper.SysRoleMapper;
import com.hsxa.form.security.mapper.SysRolePermissionMapper;
import com.hsxa.form.security.mapper.SysUserMapper;
import com.hsxa.form.security.model.CurrentUser;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 表单 ACL 的保存和查询都在这儿。
 *
 * 保存用的是「覆盖式」：前端把最终想要的那份授权列表整个传上来，
 * 我这边先全删再全插。听着有点粗暴，但省得去算增删改的差集，
 * 而且授权这玩意儿数据量不大，这么干最不容易出错。
 */
@Service
public class FormPermissionService {

    // 授权主体就这三种，别的一律不认
    private static final Set<String> PRINCIPAL_TYPES = Set.of("USER", "ROLE", "DEPT");

    // 权限码的顺序不是随便排的，返回给前端的时候按这个顺序展示，看着舒服
    private static final List<String> PERMISSION_ORDER = List.of(
            "form:view", "form:edit", "form:publish",
            "form:data:view", "form:data:detail", "form:data:export",
            "form:data:update", "form:data:delete",
            "form:permission:manage", "form:ai:review");

    private static final Set<String> ALLOWED = Set.copyOf(PERMISSION_ORDER);

    // 权限之间有依赖，给了子权限必须把父权限一起给上
    // 比如能编辑就必须能查看，不然前端按钮都点不进去
    private static final Map<String, List<String>> DEPENDENCIES = Map.of(
            "form:edit", List.of("form:view"),
            "form:publish", List.of("form:edit"),
            "form:data:detail", List.of("form:data:view"),
            "form:data:export", List.of("form:data:view"),
            "form:data:update", List.of("form:data:view"),
            "form:data:delete", List.of("form:data:view"),
            "form:permission:manage", List.of("form:view"),
            "form:ai:review", List.of("form:data:view"));

    private final FormPermissionMapper permissionMapper;
    private final FormService formService;
    private final FormAccessService accessService;
    private final SysUserMapper userMapper;
    private final SysRoleMapper roleMapper;
    private final SysRolePermissionMapper rolePermissionMapper;
    private final SysDeptMapper deptMapper;
    private final ApplicationEventPublisher eventPublisher;

    public FormPermissionService(FormPermissionMapper permissionMapper, FormService formService,
                                 FormAccessService accessService, SysUserMapper userMapper,
                                 SysRoleMapper roleMapper, SysRolePermissionMapper rolePermissionMapper,
                                 SysDeptMapper deptMapper, ApplicationEventPublisher eventPublisher) {
        this.permissionMapper = permissionMapper;
        this.formService = formService;
        this.accessService = accessService;
        this.userMapper = userMapper;
        this.roleMapper = roleMapper;
        this.rolePermissionMapper = rolePermissionMapper;
        this.deptMapper = deptMapper;
        this.eventPublisher = eventPublisher;
    }

    public List<FormPermissionVO> list(Long formId) {
        FormTemplate biaoDan = formService.findForm(formId);

        // 没权限管理授权的人，连列表都不让看
        accessService.requirePermissionManage(biaoDan, CurrentUserHolder.get());

        LambdaQueryWrapper<FormPermission> chaXun = new LambdaQueryWrapper<>();
        chaXun.eq(FormPermission::getFormId, formId);
        chaXun.orderByAsc(FormPermission::getCreateTime);
        List<FormPermission> shouQuanLieBiao = permissionMapper.selectList(chaXun);

        return zhuanVO(shouQuanLieBiao);
    }

    @Transactional
    public List<FormPermissionVO> save(Long formId, FormPermissionSaveRequest request) {
        FormTemplate biaoDan = formService.findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requirePermissionManage(biaoDan, dangQianYongHu);

        // 改之前先留一份，审计日志里要对比 before / after
        LambdaQueryWrapper<FormPermission> chaXun = new LambdaQueryWrapper<>();
        chaXun.eq(FormPermission::getFormId, formId);
        List<FormPermission> gaiQianLieBiao = permissionMapper.selectList(chaXun);

        List<FormPermission> muBiaoLieBiao = gouJianShouQuanLieBiao(formId, request, dangQianYongHu);

        // 覆盖式保存：先清空再插入
        // 注意这两步得在同一个事务里，不然删完插失败就全没了
        LambdaQueryWrapper<FormPermission> shanChuTiaoJian = new LambdaQueryWrapper<>();
        shanChuTiaoJian.eq(FormPermission::getFormId, formId);
        permissionMapper.delete(shanChuTiaoJian);

        for (FormPermission shouQuan : muBiaoLieBiao) {
            permissionMapper.insert(shouQuan);
        }

        Map<String, Object> shenJiNeiRong = new LinkedHashMap<>();
        shenJiNeiRong.put("before", zongJieShouQuan(gaiQianLieBiao));
        shenJiNeiRong.put("after", zongJieShouQuan(muBiaoLieBiao));
        jiLuShenJi(formId, shenJiNeiRong);

        return zhuanVO(muBiaoLieBiao);
    }

    private List<FormPermission> gouJianShouQuanLieBiao(Long formId, FormPermissionSaveRequest request,
                                                        CurrentUser user) {
        // request 理论上有 @Valid 兜着，但空指针这种事还是防一手
        List<FormPermissionItem> mingXiLieBiao;
        if (request == null) {
            mingXiLieBiao = null;
        } else {
            mingXiLieBiao = request.getItems();
        }

        if (mingXiLieBiao == null) {
            return List.of();
        }

        // 一次最多 200 条，再多就说明前端或者调用方有问题了
        if (mingXiLieBiao.size() > 200) {
            throw new BizException(ErrorCode.PARAM_ERROR, "单次最多保存 200 条授权");
        }

        // 用来查重，同一个主体只能出现一次
        Set<String> zhuTiJiHe = new HashSet<>();
        List<FormPermission> jieGuo = new ArrayList<>();
        LocalDateTime xianZai = LocalDateTime.now();

        for (FormPermissionItem mingXi : mingXiLieBiao) {
            if (mingXi == null) {
                continue;
            }

            String zhuTiLeiXing = guiFanHuaLeiXing(mingXi.getPrincipalType());

            if (mingXi.getPrincipalId() == null) {
                throw new BizException(ErrorCode.PARAM_ERROR, "授权主体 ID 不能为空");
            }

            String zhuTiBiaoShi = zhuTiLeiXing + ":" + mingXi.getPrincipalId();
            if (!zhuTiJiHe.add(zhuTiBiaoShi)) {
                throw new BizException(ErrorCode.PARAM_ERROR, "授权主体重复：" + zhuTiBiaoShi);
            }

            // 用户、角色、部门都得真实存在且没被禁用
            yanZhengShouQuanZhuTi(zhuTiLeiXing, mingXi.getPrincipalId());

            // 前端可能只勾了「编辑」，这里要把依赖的「查看」自动补上
            List<String> quanXianLieBiao = zhanKaiQuanXian(mingXi.getPermissions());

            FormPermission shouQuan = new FormPermission();
            shouQuan.setFormId(formId);
            shouQuan.setPrincipalType(zhuTiLeiXing);
            shouQuan.setPrincipalId(mingXi.getPrincipalId());
            shouQuan.setPermissions(JsonUtils.toJson(quanXianLieBiao));

            // 只有部门才谈得上「包含子部门」，其他类型一律存 0
            // includeChild 没传的时候默认算 true，这是产品那边定的
            boolean shiBuMen = "DEPT".equals(zhuTiLeiXing);
            boolean baoHanZiBuMen = !Boolean.FALSE.equals(mingXi.getIncludeChild());
            if (shiBuMen && baoHanZiBuMen) {
                shouQuan.setIncludeChild(1);
            } else {
                shouQuan.setIncludeChild(0);
            }

            // 过期时间必须是将来，传个昨天的时间没意义
            if (mingXi.getExpireTime() != null && !mingXi.getExpireTime().isAfter(xianZai)) {
                throw new BizException(ErrorCode.PARAM_ERROR, "授权有效期必须晚于当前时间");
            }
            shouQuan.setExpireTime(mingXi.getExpireTime());
            shouQuan.setCreateBy(user.getId());
            shouQuan.setCreateTime(xianZai);

            jieGuo.add(shouQuan);
        }

        return jieGuo;
    }

    private String guiFanHuaLeiXing(String principalType) {
        // 前端有时候会传小写或者带空格，先收拾干净再说
        String leiXing;
        if (principalType == null) {
            leiXing = "";
        } else {
            leiXing = principalType.trim().toUpperCase();
        }

        if (!PRINCIPAL_TYPES.contains(leiXing)) {
            throw new BizException(ErrorCode.PARAM_ERROR, "授权主体类型只能为 USER/ROLE/DEPT");
        }
        return leiXing;
    }

    private void yanZhengShouQuanZhuTi(String principalType, Long principalId) {
        // 分三种主体分别查，别想着用一条 SQL 搞定，那样更绕
        if ("USER".equals(principalType)) {
            SysUser yongHu = userMapper.selectById(principalId);
            if (yongHu == null || !Integer.valueOf(1).equals(yongHu.getStatus())) {
                throw new BizException(ErrorCode.PARAM_ERROR, "被授权用户不存在或已禁用");
            }
            return;
        }

        if ("ROLE".equals(principalType)) {
            SysRole jiaoSe = roleMapper.selectById(principalId);
            if (jiaoSe == null || !Integer.valueOf(1).equals(jiaoSe.getStatus())) {
                throw new BizException(ErrorCode.PARAM_ERROR, "被授权角色不存在或已禁用");
            }

            // 空角色一个权限都没有，授了也没用，直接拒绝
            LambdaQueryWrapper<SysRolePermission> chaXun = new LambdaQueryWrapper<>();
            chaXun.eq(SysRolePermission::getRoleId, principalId);
            Long shuLiang = rolePermissionMapper.selectCount(chaXun);
            if (shuLiang == null || shuLiang == 0) {
                throw new BizException(ErrorCode.PARAM_ERROR, "不能授权空角色");
            }
            return;
        }

        if ("DEPT".equals(principalType)) {
            SysDept buMen = deptMapper.selectById(principalId);
            if (buMen == null || !Integer.valueOf(1).equals(buMen.getStatus())) {
                throw new BizException(ErrorCode.PARAM_ERROR, "被授权部门不存在或已禁用");
            }
            return;
        }

        throw new BizException(ErrorCode.PARAM_ERROR, "不支持的授权主体类型");
    }

    private List<String> zhanKaiQuanXian(List<String> requested) {
        if (requested == null || requested.isEmpty()) {
            throw new BizException(ErrorCode.PARAM_ERROR, "授权权限不能为空");
        }

        // 用 LinkedHashSet，既能去重又能保持插入顺序
        Set<String> yiShouQuan = new LinkedHashSet<>();

        for (String yuanShiQuanXian : requested) {
            if (!StringUtils.hasText(yuanShiQuanXian)) {
                continue;
            }

            String quanXianMa = yuanShiQuanXian.trim();

            // 不认识的一律打回，别默默忽略，不然前端会以为保存成功了
            if (!ALLOWED.contains(quanXianMa)) {
                throw new BizException(ErrorCode.PARAM_ERROR, "不支持的表单权限：" + quanXianMa);
            }

            diGuiBuYiLai(quanXianMa, yiShouQuan);
        }

        // 全是空白字符串的情况也得拦住
        if (yiShouQuan.isEmpty()) {
            throw new BizException(ErrorCode.PARAM_ERROR, "授权权限不能为空");
        }

        // 最后按固定顺序排一遍，保证每次返回的顺序都一样
        List<String> paiXuHou = new ArrayList<>();
        for (String quanXianMa : PERMISSION_ORDER) {
            if (yiShouQuan.contains(quanXianMa)) {
                paiXuHou.add(quanXianMa);
            }
        }
        return paiXuHou;
    }

    private void diGuiBuYiLai(String code, Set<String> granted) {
        // add 返回 false 说明之前已经加过了，直接结束，省得死循环
        if (!granted.add(code)) {
            return;
        }

        List<String> yiLaiLieBiao = DEPENDENCIES.getOrDefault(code, List.of());
        for (String yiLai : yiLaiLieBiao) {
            diGuiBuYiLai(yiLai, granted);
        }
    }

    private List<FormPermissionVO> zhuanVO(List<FormPermission> permissions) {
        // 先把三种主体的名字批量查出来，不然循环里查库会慢死
        Map<Long, String> yongHuMap = new HashMap<>();
        Map<Long, String> jiaoSeMap = new HashMap<>();
        Map<Long, String> buMenMap = new HashMap<>();

        Set<Long> yongHuIds = new LinkedHashSet<>();
        Set<Long> jiaoSeIds = new LinkedHashSet<>();
        Set<Long> buMenIds = new LinkedHashSet<>();

        for (FormPermission shouQuan : permissions) {
            if ("USER".equals(shouQuan.getPrincipalType())) {
                yongHuIds.add(shouQuan.getPrincipalId());
            } else if ("ROLE".equals(shouQuan.getPrincipalType())) {
                jiaoSeIds.add(shouQuan.getPrincipalId());
            } else if ("DEPT".equals(shouQuan.getPrincipalType())) {
                buMenIds.add(shouQuan.getPrincipalId());
            }
        }

        if (!yongHuIds.isEmpty()) {
            for (SysUser yongHu : userMapper.selectBatchIds(yongHuIds)) {
                yongHuMap.put(yongHu.getId(), yongHu.getRealName());
            }
        }

        if (!jiaoSeIds.isEmpty()) {
            for (SysRole jiaoSe : roleMapper.selectBatchIds(jiaoSeIds)) {
                jiaoSeMap.put(jiaoSe.getId(), jiaoSe.getName());
            }
        }

        if (!buMenIds.isEmpty()) {
            for (SysDept buMen : deptMapper.selectBatchIds(buMenIds)) {
                buMenMap.put(buMen.getId(), buMen.getName());
            }
        }

        List<FormPermissionVO> jieGuo = new ArrayList<>();

        for (FormPermission shouQuan : permissions) {
            FormPermissionVO vo = new FormPermissionVO();
            vo.setId(shouQuan.getId());
            vo.setFormId(shouQuan.getFormId());
            vo.setPrincipalType(shouQuan.getPrincipalType());
            vo.setPrincipalId(shouQuan.getPrincipalId());

            // 主体名称根据类型去对应的 map 里捞
            String zhuTiMingCheng = null;
            switch (shouQuan.getPrincipalType()) {
                case "USER":
                    zhuTiMingCheng = yongHuMap.get(shouQuan.getPrincipalId());
                    break;
                case "ROLE":
                    zhuTiMingCheng = jiaoSeMap.get(shouQuan.getPrincipalId());
                    break;
                case "DEPT":
                    zhuTiMingCheng = buMenMap.get(shouQuan.getPrincipalId());
                    break;
                default:
                    zhuTiMingCheng = null;
                    break;
            }
            vo.setPrincipalName(zhuTiMingCheng);

            // 权限字段在库里是 JSON 字符串，取出来得反序列化
            List<String> quanXianMa = JsonUtils.fromJson(shouQuan.getPermissions(),
                    new TypeReference<>() {
                    });
            if (quanXianMa == null) {
                vo.setPermissions(List.of());
            } else {
                vo.setPermissions(quanXianMa);
            }

            vo.setIncludeChild(shouQuan.getIncludeChild());
            vo.setExpireTime(shouQuan.getExpireTime());
            vo.setCreateTime(shouQuan.getCreateTime());
            jieGuo.add(vo);
        }

        return jieGuo;
    }

    private List<Map<String, Object>> zongJieShouQuan(List<FormPermission> permissions) {
        // 审计里不用存完整实体，挑几个关键字段就够了
        List<Map<String, Object>> jieGuo = new ArrayList<>();

        for (FormPermission shouQuan : permissions) {
            Map<String, Object> hang = new LinkedHashMap<>();
            hang.put("principalType", shouQuan.getPrincipalType());
            hang.put("principalId", shouQuan.getPrincipalId());
            hang.put("permissions", shouQuan.getPermissions());
            hang.put("includeChild", shouQuan.getIncludeChild());
            jieGuo.add(hang);
        }

        return jieGuo;
    }

    private void jiLuShenJi(Long formId, Object detail) {
        CurrentUser dangQianYongHu = CurrentUserHolder.getOrNull();

        AuditEvent shiJian = AuditEvent.builder()
                .traceId(TraceContext.getTraceId())
                .userId(dangQianYongHu == null ? null : dangQianYongHu.getId())
                .userName(dangQianYongHu == null ? null : dangQianYongHu.getUsername())
                .action(AuditActions.FORM_PERMISSION_CHANGE)
                .resourceType("FORM")
                .resourceId(String.valueOf(formId))
                .detail(detail)
                .result("SUCCESS")
                .build();

        eventPublisher.publishEvent(shiJian);
    }
}
