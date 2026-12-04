package com.hsxa.form.form.schema;

import com.fasterxml.jackson.databind.JsonNode;
import lombok.Data;

import java.util.ArrayList;
import java.util.List;

@Data
/**
 * FieldSchema —— 这个类描述的是表单结构里的一个节点。说白了就是字段、规则这些配置在 Java 这边的映射。
 */
public class FieldSchema {

    private String id;
    private String key;
    private String type;
    private String label;
    private String placeholder;
    private String description;
    private Boolean required;
    private Integer width;
    private Object defaultValue;
    private JsonNode props;
    private List<ValidationRule> validators = new ArrayList<>();
    private JsonNode showWhen;
    private String formula;
    private JsonNode ai;
    private JsonNode permissions;
    private List<FieldSchema> children = new ArrayList<>();

    public boolean isLayout() {
        return FormSchemaTypes.LAYOUT_TYPES.contains(type);
    }

    public boolean isSubform() {
        return "subform".equals(type);
    }

    public List<ValidationRule> safeValidators() {
        return validators == null ? List.of() : validators;
    }

    public List<FieldSchema> safeChildren() {
        return children == null ? List.of() : children;
    }
}
