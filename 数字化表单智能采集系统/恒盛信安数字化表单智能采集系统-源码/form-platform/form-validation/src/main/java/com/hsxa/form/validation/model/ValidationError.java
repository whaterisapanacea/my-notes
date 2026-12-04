package com.hsxa.form.validation.model;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * 字段级校验错误。rowPath 是给子表单行定位用的，比如 subform[0].fieldKey。
 *
 * 这几个字段名别乱改，前端和接口文档都按这个来的。我之前把 severity 写成
 * level，结果前端一直拿不到值，查了半个钟头。
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class ValidationError {

    private String fieldKey;
    private String rowPath;
    private String ruleId;
    private String message;
    private String severity;

    public ValidationError(String fieldKey, String ruleId, String message) {
        this.fieldKey = fieldKey;
        this.ruleId = ruleId;
        this.message = message;
        // 三个参数的构造默认就是 error，warning 那种得用全参构造
        this.severity = "error";
    }

    public String getPath() {
        // rowPath 为空就退回 fieldKey，前端拿这个当定位用的 key
        if (rowPath == null || rowPath.isBlank()) {
            return fieldKey;
        }
        return rowPath;
    }
}
