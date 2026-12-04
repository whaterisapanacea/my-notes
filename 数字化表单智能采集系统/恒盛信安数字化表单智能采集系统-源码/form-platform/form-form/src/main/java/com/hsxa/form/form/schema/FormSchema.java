package com.hsxa.form.form.schema;

import com.fasterxml.jackson.databind.JsonNode;
import lombok.Data;

import java.util.ArrayList;
import java.util.List;

@Data
/**
 * FormSchema —— Schema 相关的定义类，字段跟前端那份 DSL 是对着的。改之前两头都得看一眼，不然前后端对不上。
 */
public class FormSchema {

    private String schemaVersion;
    private Long formId;
    private String formCode;
    private String title;
    private String description;
    private JsonNode layout;
    private JsonNode settings;
    private List<FieldSchema> fields = new ArrayList<>();
}
