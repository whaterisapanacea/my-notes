package com.hsxa.form.form.model;

import com.fasterxml.jackson.databind.JsonNode;
import lombok.Data;

import java.time.LocalDateTime;

@Data
/**
 * FormSchemaVO —— 传参用的 DTO，字段含义看名字基本能猜出来。校验啥的不在这儿做，交给上游去管。
 */
public class FormSchemaVO {

    private Long revision;
    private Long versionId;
    private Integer versionNo;
    private JsonNode schema;
    private LocalDateTime updateTime;
}
