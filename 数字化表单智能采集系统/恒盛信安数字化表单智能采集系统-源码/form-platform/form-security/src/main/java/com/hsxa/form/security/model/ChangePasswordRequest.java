package com.hsxa.form.security.model;

import jakarta.validation.constraints.NotBlank;

/**
 * 改密码的请求体。旧密码和新密码都得填，校验注解别删，
 * 删了之后空值会一路传到 service，报的错就不好看了。
 */
public class ChangePasswordRequest {

    @NotBlank(message = "请输入原密码")
    private String oldPassword;

    @NotBlank(message = "请输入新密码")
    private String newPassword;

    public String getOldPassword() {
        return oldPassword;
    }

    public void setOldPassword(String oldPassword) {
        this.oldPassword = oldPassword;
    }

    public String getNewPassword() {
        return newPassword;
    }

    public void setNewPassword(String newPassword) {
        this.newPassword = newPassword;
    }
}
