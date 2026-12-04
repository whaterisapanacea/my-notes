package com.hsxa.form.form.model;

import lombok.Data;

import java.time.LocalDateTime;

@Data
/**
 * FormVersionVO —— 传参用的 DTO，字段含义看名字基本能猜出来。校验啥的不在这儿做，交给上游去管。
 */
public class FormVersionVO {

    private Long id;
    private Long formId;
    private Integer versionNo;
    private Integer fieldCount;
    private String changeLog;
    private String status;
    private Long publishedBy;
    private LocalDateTime publishedTime;
    private Long createBy;
    private LocalDateTime createTime;
}
