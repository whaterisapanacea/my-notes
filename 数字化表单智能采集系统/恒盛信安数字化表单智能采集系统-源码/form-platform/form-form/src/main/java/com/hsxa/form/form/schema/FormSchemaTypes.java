package com.hsxa.form.form.schema;

import java.util.List;
import java.util.Set;

/**
 * 组件类型与校验类型注册表，严格对齐 docs/03.3.1 与 docs/04.2。
 */
/**
 * FormSchemaTypes —— Schema 相关的定义类，字段跟前端那份 DSL 是对着的。改之前两头都得看一眼，不然前后端对不上。
 *
 * 这几个集合里的字符串就是前后端约定的"暗号"，input、required、eq 这些。
 * 千万别顺手改拼写，前端那边 engine.ts 和 ruleMessages.ts 是照着同一套写的，改一头就对不上了。
 */
public final class FormSchemaTypes {

    public static final Set<String> SUPPORTED_TYPES = Set.of(
            "input", "textarea", "number", "radio", "checkbox", "select",
            "date", "time", "dateRange", "rate", "slider", "switch",
            "upload", "image", "address", "userPicker", "deptPicker", "cascader",
            "subform", "formula",
            "group", "columns", "divider", "paragraph", "spacer"
    );

    public static final Set<String> LAYOUT_TYPES = Set.of("group", "columns", "divider", "paragraph", "spacer");

    public static final Set<String> CONTAINER_TYPES = Set.of("group", "columns", "subform");

    public static final Set<String> OPTION_TYPES = Set.of("radio", "checkbox", "select", "cascader");

    public static final List<String> VALIDATOR_TYPES = List.of(
            "required", "length", "numberRange", "pattern", "email", "phone", "idCard", "url",
            "postalCode", "dateRange", "timeRange", "fileType", "fileSize", "fileCount",
            "unique", "compare", "expression", "asyncRemote", "custom"
    );

    public static final List<String> CONDITION_OPERATORS = List.of(
            "eq", "ne", "in", "notIn", "gt", "ge", "lt", "le", "contains", "notContains",
            "empty", "notEmpty", "between"
    );

    private FormSchemaTypes() {
    }
}
