package com.hsxa.form.form.model;

import lombok.Data;

import java.time.LocalDateTime;

@Data
/**
 * ShareLinkCreateRequest —— 返回给前端的一个视图对象，字段是挑过的，不是数据库里有啥就给啥，隐私那一块不能往外漏。
 */
public class ShareLinkCreateRequest {

    private String name;
    private LocalDateTime expireTime;
    private Integer maxUses;
    private String password;
    private String channel;
    private Integer status;
}
