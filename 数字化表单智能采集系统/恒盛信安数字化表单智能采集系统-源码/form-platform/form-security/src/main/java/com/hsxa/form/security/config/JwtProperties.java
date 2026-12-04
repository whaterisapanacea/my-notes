package com.hsxa.form.security.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * JWT 配置，对应 app.jwt。
 * accessTtl 和 refreshTtl 单位都是秒，别当成毫秒填，填错了令牌当场过期，很难查。
 */
@ConfigurationProperties(prefix = "app.jwt")
public class JwtProperties {

    private String secret;
    private long accessTtl = 1800;
    private long refreshTtl = 604800;

    public String getSecret() {
        return secret;
    }

    public void setSecret(String secret) {
        this.secret = secret;
    }

    public long getAccessTtl() {
        return accessTtl;
    }

    public void setAccessTtl(long accessTtl) {
        this.accessTtl = accessTtl;
    }

    public long getRefreshTtl() {
        return refreshTtl;
    }

    public void setRefreshTtl(long refreshTtl) {
        this.refreshTtl = refreshTtl;
    }
}
