package com.hsxa.form.form.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.fasterxml.jackson.core.type.TypeReference;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.form.entity.FormPermission;
import com.hsxa.form.form.entity.FormTemplate;
import com.hsxa.form.form.mapper.FormPermissionMapper;
import com.hsxa.form.security.entity.SysDept;
import com.hsxa.form.security.mapper.SysDeptMapper;
import com.hsxa.form.security.model.CurrentUser;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.List;

/**
 * 四层权限中的表单 ACL 与数据范围判断。
 * 单条数据操作必须在服务端重新校验，防 IDOR。
 */
@Service
/**
 * FormAccessService —— 服务层，Controller 调的就是它。别在里面写太绕的东西，后面维护的人会骂街的。
 */
public class FormAccessService {

    private final FormPermissionMapper permissionMapper;
    private final SysDeptMapper deptMapper;

    public FormAccessService(FormPermissionMapper permissionMapper, SysDeptMapper deptMapper) {
        this.permissionMapper = permissionMapper;
        this.deptMapper = deptMapper;
    }

    public void requireView(FormTemplate form, CurrentUser user) {
        if (!canView(form, user)) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }

    public void requireEdit(FormTemplate form, CurrentUser user) {
        if (!canEdit(form, user)) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }

    public void requirePublish(FormTemplate form, CurrentUser user) {
        if (!canPublish(form, user)) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }

    public void requireDelete(FormTemplate form, CurrentUser user) {
        if (!canDelete(form, user)) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }

    public void requireDataView(FormTemplate form, CurrentUser user) {
        if (!canViewData(form, user)) {
            throw new BizException(ErrorCode.DATA_SCOPE_DENIED);
        }
    }

    public void requireExport(FormTemplate form, CurrentUser user) {
        if (!canExport(form, user)) {
            throw new BizException(ErrorCode.DATA_SCOPE_DENIED);
        }
    }

    public void requirePermissionManage(FormTemplate form, CurrentUser user) {
        if (!canManagePermission(form, user)) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }

    public void requireEditData(FormTemplate form, CurrentUser user) {
        if (!canViewData(form, user) || !(isOwnerOrSuper(form, user) || user.hasRole("FORM_ADMIN")
                || hasAcl(form.getId(), user, "form:data:update")
                || user.hasPermission("form:data:update") && inDeptScope(form.getDeptId(), user))) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }

    public void requireDeleteData(FormTemplate form, CurrentUser user) {
        if (!canViewData(form, user) || !(isOwnerOrSuper(form, user) || user.hasRole("FORM_ADMIN")
                || hasAcl(form.getId(), user, "form:data:delete")
                || user.hasPermission("form:data:delete") && inDeptScope(form.getDeptId(), user))) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }

    public boolean canView(FormTemplate form, CurrentUser user) {
        if (isOwnerOrSuper(form, user)) {
            return true;
        }
        if (hasAcl(form.getId(), user, "form:view")) {
            return true;
        }
        if (user.hasRole("FORM_ADMIN")) {
            return true;
        }
        if ((user.hasPermission("form:template:edit") || user.hasPermission("form:template:publish"))
                && inDeptScope(form.getDeptId(), user)) {
            return true;
        }
        if (user.hasPermission("form:template:view") && "PUBLISHED".equals(form.getStatus())) {
            return true;
        }
        return user.hasPermission("form:data:view") && inDeptScope(form.getDeptId(), user);
    }

    public boolean canEdit(FormTemplate form, CurrentUser user) {
        if (isOwnerOrSuper(form, user) || user.hasRole("FORM_ADMIN")) {
            return true;
        }
        if (hasAcl(form.getId(), user, "form:edit")) {
            return true;
        }
        return user.hasPermission("form:template:edit") && inDeptScope(form.getDeptId(), user);
    }

    public boolean canPublish(FormTemplate form, CurrentUser user) {
        if (isOwnerOrSuper(form, user) || user.hasRole("FORM_ADMIN")) {
            return true;
        }
        if (hasAcl(form.getId(), user, "form:publish")) {
            return true;
        }
        return user.hasPermission("form:template:publish") && inDeptScope(form.getDeptId(), user);
    }

    public boolean canDelete(FormTemplate form, CurrentUser user) {
        if (isOwnerOrSuper(form, user) || user.hasRole("FORM_ADMIN")) {
            return true;
        }
        return user.hasPermission("form:template:delete") && inDeptScope(form.getDeptId(), user);
    }

    public boolean canViewData(FormTemplate form, CurrentUser user) {
        if (isOwnerOrSuper(form, user) || user.hasRole("FORM_ADMIN")) {
            return true;
        }
        if (hasAcl(form.getId(), user, "form:data:view")) {
            return true;
        }
        return user.hasPermission("form:data:view") && inDeptScope(form.getDeptId(), user);
    }

    public boolean canExport(FormTemplate form, CurrentUser user) {
        if (!canViewData(form, user)) {
            return false;
        }
        if (isOwnerOrSuper(form, user) || user.hasRole("FORM_ADMIN")) {
            return true;
        }
        if (hasAcl(form.getId(), user, "form:data:export")) {
            return true;
        }
        return user.hasPermission("form:data:export");
    }

    public boolean canManagePermission(FormTemplate form, CurrentUser user) {
        if (isOwnerOrSuper(form, user) || user.hasRole("FORM_ADMIN")) {
            return true;
        }
        if (hasAcl(form.getId(), user, "form:permission:manage")) {
            return true;
        }
        return user.hasPermission("form:permission:manage") && inDeptScope(form.getDeptId(), user);
    }

    public boolean hasAcl(Long formId, CurrentUser user, String permission) {
        if (formId == null || user == null) {
            return false;
        }
        List<FormPermission> permissions = permissionMapper.selectList(
                new LambdaQueryWrapper<FormPermission>()
                        .eq(FormPermission::getFormId, formId)
                        .and(w -> w.isNull(FormPermission::getExpireTime)
                                .or().gt(FormPermission::getExpireTime, LocalDateTime.now())));
        for (FormPermission item : permissions) {
            if (!principalMatches(item, user)) {
                continue;
            }
            List<String> codes = JsonUtils.fromJson(item.getPermissions(), new TypeReference<>() {
            });
            if (codes != null && (codes.contains("*") || codes.contains(permission))) {
                return true;
            }
        }
        return false;
    }

    public boolean inDeptScope(Long targetDeptId, CurrentUser user) {
        if (targetDeptId == null || user == null || user.getDeptId() == null) {
            return false;
        }
        if (targetDeptId.equals(user.getDeptId())) {
            return true;
        }
        SysDept target = deptMapper.selectById(targetDeptId);
        SysDept own = deptMapper.selectById(user.getDeptId());
        if (target == null || own == null || !StringUtils.hasText(target.getPath())
                || !StringUtils.hasText(own.getPath())) {
            return false;
        }
        return target.getPath().startsWith(own.getPath());
    }

    private boolean principalMatches(FormPermission item, CurrentUser user) {
        if (item.getPrincipalType() == null || item.getPrincipalId() == null) {
            return false;
        }
        return switch (item.getPrincipalType()) {
            case "USER" -> item.getPrincipalId().equals(user.getId());
            case "ROLE" -> user.getRoleIds() != null && user.getRoleIds().contains(item.getPrincipalId());
            case "DEPT" -> item.getPrincipalId().equals(user.getDeptId())
                    || (Integer.valueOf(1).equals(item.getIncludeChild())
                    && inDeptScope(item.getPrincipalId(), user));
            default -> false;
        };
    }

    private boolean isOwnerOrSuper(FormTemplate form, CurrentUser user) {
        return user != null && (user.isSuperAdmin()
                || (form.getOwnerId() != null && form.getOwnerId().equals(user.getId())));
    }
}
