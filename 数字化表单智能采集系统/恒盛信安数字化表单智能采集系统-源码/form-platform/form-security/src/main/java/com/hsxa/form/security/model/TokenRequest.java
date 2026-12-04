package com.hsxa.form.security.model;

/**
 * 刷新令牌的请求体，就一个字段，简单得很。
 * 前端一般从 localStorage 里拿出来放这儿。
 */
public class TokenRequest {

    private String refreshToken;

    public String getRefreshToken() {
        return refreshToken;
    }

    public void setRefreshToken(String refreshToken) {
        this.refreshToken = refreshToken;
    }
}
