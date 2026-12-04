package com.hsxa.form.form.schema;

import com.fasterxml.jackson.annotation.JsonAnyGetter;
import com.fasterxml.jackson.annotation.JsonAnySetter;
import lombok.Data;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 校验规则 DSL：{ id, type, message, trigger[], severity, condition?, ...params }。
 * 文档示例把 min/max/pattern 等参数平铺在规则对象中，这里用 anySetter 兼容平铺与 params 两种写法。
 */
@Data
/**
 * ValidationRule —— 表单 Schema 用的数据结构。字段不算多，但每个都有用，先别动它。
 */
public class ValidationRule {

    private String id;
    private String type;
    private String message;
    private List<String> trigger;
    private String severity;
    private Object condition;

    private Map<String, Object> params = new LinkedHashMap<>();

    @JsonAnySetter
    public void putParam(String key, Object value) {
        params.put(key, value);
    }

    @JsonAnyGetter
    public Map<String, Object> anyParams() {
        return params;
    }

    public Object param(String key) {
        return params.get(key);
    }

    public String stringParam(String key) {
        Object value = params.get(key);
        return value == null ? null : String.valueOf(value);
    }

    public Integer intParam(String key) {
        Object value = params.get(key);
        if (value instanceof Number number) {
            return number.intValue();
        }
        if (value == null) {
            return null;
        }
        try {
            return Integer.parseInt(String.valueOf(value));
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
