package com.hsxa.form.submission.model;

import com.fasterxml.jackson.databind.JsonNode;
import lombok.Data;

import java.time.LocalDateTime;
import java.util.Map;

@Data
/**
 * PublicFormVO —— 返回给前端的一个视图对象，字段是挑过的，不是数据库里有啥就给啥，隐私那一块不能往外漏。
 */
public class PublicFormVO {

    private String formCode;
    private String title;
    private Long versionId;
    private JsonNode schema;
    private Map<String, Object> access;
    private Map<String, Object> settings;
    private LocalDateTime serverTime;
    private Long formId;
    private String shareChannel;
}
