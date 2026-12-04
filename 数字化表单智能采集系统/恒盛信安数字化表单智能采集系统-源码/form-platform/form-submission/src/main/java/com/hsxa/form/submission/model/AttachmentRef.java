package com.hsxa.form.submission.model;

import lombok.Data;

@Data
/**
 * AttachmentRef —— 传参用的 DTO，字段含义看名字基本能猜出来。校验啥的不在这儿做，交给上游去管。
 */
public class AttachmentRef {

    private Long fileId;
    private String fieldKey;
}
