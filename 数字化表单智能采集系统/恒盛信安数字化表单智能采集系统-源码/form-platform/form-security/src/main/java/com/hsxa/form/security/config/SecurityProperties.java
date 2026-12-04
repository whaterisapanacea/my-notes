package com.hsxa.form.security.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * 登录安全相关的配置，对应 app.security。
 * 失败次数、锁定时长、Redis 里的 key 前缀都在这儿，改前缀记得同步清一下旧数据。
 */
@ConfigurationProperties(prefix = "app.security")
public class SecurityProperties {

    private int loginMaxFail = 5;
    private int loginLockMinutes = 15;
    private String tokenBlacklistPrefix = "auth:blacklist:";
    private String loginFailPrefix = "auth:fail:";

    public int getLoginMaxFail() {
        return loginMaxFail;
    }

    public void setLoginMaxFail(int loginMaxFail) {
        this.loginMaxFail = loginMaxFail;
    }

    public int getLoginLockMinutes() {
        return loginLockMinutes;
    }

    public void setLoginLockMinutes(int loginLockMinutes) {
        this.loginLockMinutes = loginLockMinutes;
    }

    public String getTokenBlacklistPrefix() {
        return tokenBlacklistPrefix;
    }

    public void setTokenBlacklistPrefix(String tokenBlacklistPrefix) {
        this.tokenBlacklistPrefix = tokenBlacklistPrefix;
    }

    public String getLoginFailPrefix() {
        return loginFailPrefix;
    }

    public void setLoginFailPrefix(String loginFailPrefix) {
        this.loginFailPrefix = loginFailPrefix;
    }
}
