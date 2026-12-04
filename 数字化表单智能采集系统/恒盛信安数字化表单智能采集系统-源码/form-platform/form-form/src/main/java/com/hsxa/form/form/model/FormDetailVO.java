package com.hsxa.form.form.model;

import com.fasterxml.jackson.databind.JsonNode;
import lombok.Data;
import lombok.EqualsAndHashCode;

import java.time.LocalDateTime;

@Data
@EqualsAndHashCode(callSuper = true)
/**
 * FormDetailVO —— 返回给前端的一个视图对象，字段是挑过的，不是数据库里有啥就给啥，隐私那一块不能往外漏。
 */
public class FormDetailVO extends FormListItemVO {

    private Integer submitLimit;
    private String limitPeriod;
    private LocalDateTime startTime;
    private LocalDateTime endTime;
    private Integer quota;
    private Integer versionNo;
    private JsonNode schema;
}
