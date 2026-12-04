package com.hsxa.form.security.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * 加密相关的配置，对应 application.yml 里的 app.crypto。
 * dataKey 是 AES 用的，hmacKey 是等值检索用的，两个别配成一样的。
 */
@ConfigurationProperties(prefix = "app.crypto")
public class CryptoProperties {

    private String dataKey;
    private String hmacKey;

    public String getDataKey() {
        return dataKey;
    }

    public void setDataKey(String dataKey) {
        this.dataKey = dataKey;
    }

    public String getHmacKey() {
        return hmacKey;
    }

    public void setHmacKey(String hmacKey) {
        this.hmacKey = hmacKey;
    }
}
