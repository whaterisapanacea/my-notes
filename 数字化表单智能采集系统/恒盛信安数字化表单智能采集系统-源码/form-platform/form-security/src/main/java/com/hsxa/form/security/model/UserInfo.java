package com.hsxa.form.security.model;

import java.util.Set;

/**
 * 返回给前端的用户信息，比 CurrentUser 少了一些内部字段，比如 roleIds。
 * 这里是从 CurrentUser 转过来的，字段名跟接口文档一致，别随手加。
 */
public class UserInfo {

    private Long id;
    private String username;
    private String realName;
    private Long deptId;
    private String deptName;
    private String avatar;
    private String email;
    private Set<String> roles;
    private Set<String> permissions;
    private boolean superAdmin;

    public static UserInfo from(CurrentUser user) {
        // 一个个 set，虽然啰嗦，但比 BeanUtils 那种反射稳，字段加了也能立刻发现
        UserInfo xinXi = new UserInfo();
        xinXi.setId(user.getId());
        xinXi.setUsername(user.getUsername());
        xinXi.setRealName(user.getRealName());
        xinXi.setDeptId(user.getDeptId());
        xinXi.setDeptName(user.getDeptName());
        xinXi.setAvatar(user.getAvatar());
        xinXi.setEmail(user.getEmail());
        xinXi.setRoles(user.getRoles());
        xinXi.setPermissions(user.getPermissions());
        xinXi.setSuperAdmin(user.isSuperAdmin());
        return xinXi;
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
        this.roles = roles;
    }

    public Set<String> getPermissions() {
        return permissions;
    }

    public void setPermissions(Set<String> permissions) {
        this.permissions = permissions;
    }

    public boolean isSuperAdmin() {
        return superAdmin;
    }

    public void setSuperAdmin(boolean superAdmin) {
        this.superAdmin = superAdmin;
    }
}
