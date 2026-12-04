package com.hsxa.form.security.model;

import java.io.Serializable;
import java.util.LinkedHashSet;
import java.util.Set;

/**
 * 当前登录用户的上下文，放 SecurityContext 里到处传。
 * 权限码的规则按 docs/06.2.2 来，支持 "*" 全权限和 "form:*" 这种前缀通配。
 * 这个类会被序列化进 Redis，所以实现了 Serializable，加字段的时候注意兼容。
 */
public class CurrentUser implements Serializable {

    private Long id;
    private String username;
    private String realName;
    private Long deptId;
    private String deptName;
    private String avatar;
    private String email;
    private Set<String> roles = new LinkedHashSet<>();
    private Set<Long> roleIds = new LinkedHashSet<>();
    private Set<String> permissions = new LinkedHashSet<>();
    private boolean superAdmin;

    public boolean hasPermission(String code) {
        // 没传权限码就当好使，有些通用方法不挂具体权限
        if (code == null || code.isBlank()) {
            return true;
        }
        // 超管、全权限、精确匹配，这三种都直接过
        if (superAdmin || permissions.contains("*") || permissions.contains(code)) {
            return true;
        }
        // 再挨个看有没有前缀通配的，比如 form:* 能覆盖 form:create
        for (String yiGeQuanXian : permissions) {
            if (yiGeQuanXian.endsWith(":*")) {
                // 把最后的 * 去掉，剩下的当前缀比
                String qianZhui = yiGeQuanXian.substring(0, yiGeQuanXian.length() - 1);
                if (code.startsWith(qianZhui)) {
                    return true;
                }
            }
        }
        return false;
    }

    public boolean hasRole(String roleCode) {
        // 角色判断简单粗暴，直接看集合里有没有
        return roles.contains(roleCode);
    }

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getRealName() {
        return realName;
    }

    public void setRealName(String realName) {
        this.realName = realName;
    }

    public Long getDeptId() {
        return deptId;
    }

    public void setDeptId(Long deptId) {
        this.deptId = deptId;
    }

    public String getDeptName() {
        return deptName;
    }

    public void setDeptName(String deptName) {
        this.deptName = deptName;
    }

    public String getAvatar() {
        return avatar;
    }

    public void setAvatar(String avatar) {
        this.avatar = avatar;
    }

    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }

    public Set<String> getRoles() {
        return roles;
    }

    public void setRoles(Set<String> roles) {
        // 传 null 就换成空集合，别让后面 for 循环直接 NPE
        if (roles == null) {
            this.roles = new LinkedHashSet<>();
        } else {
            this.roles = roles;
        }
    }

    public Set<Long> getRoleIds() {
        return roleIds;
    }

    public void setRoleIds(Set<Long> roleIds) {
        if (roleIds == null) {
            this.roleIds = new LinkedHashSet<>();
        } else {
            this.roleIds = roleIds;
        }
    }

    public Set<String> getPermissions() {
        return permissions;
    }

    public void setPermissions(Set<String> permissions) {
        if (permissions == null) {
            this.permissions = new LinkedHashSet<>();
        } else {
            this.permissions = permissions;
        }
    }

    public boolean isSuperAdmin() {
        return superAdmin;
    }

    public void setSuperAdmin(boolean superAdmin) {
        this.superAdmin = superAdmin;
    }
}
