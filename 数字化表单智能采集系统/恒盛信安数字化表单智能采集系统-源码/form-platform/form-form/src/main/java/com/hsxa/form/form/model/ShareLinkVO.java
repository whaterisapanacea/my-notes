package com.hsxa.form.form.model;

import lombok.Data;

import java.time.LocalDateTime;

@Data
/**
 * ShareLinkVO —— 传参用的 DTO，字段含义看名字基本能猜出来。校验啥的不在这儿做，交给上游去管。
 */
public class ShareLinkVO {

    private Long id;
    private String name;
    private String token;
    private String url;
    private LocalDateTime expireTime;
    private Integer maxUses;
    private Integer usedCount;
    private String channel;
    private Integer status;
    private LocalDateTime createTime;
}
