package com.hsxa.form.security.model;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

/**
 * 管理员重置别人密码的请求体。
 * userId 是必填的，别指望从当前登录人身上猜，那是改密码不是重置。
 */
public class ResetPasswordRequest {

    @NotNull(message = "请选择用户")
    private Long userId;

    @NotBlank(message = "请输入新密码")
    private String newPassword;

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public String getNewPassword() {
        return newPassword;
    }

    public void setNewPassword(String newPassword) {
        this.newPassword = newPassword;
    }
}
