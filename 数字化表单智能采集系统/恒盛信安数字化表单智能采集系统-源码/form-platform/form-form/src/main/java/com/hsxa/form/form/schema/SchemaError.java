package com.hsxa.form.form.schema;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
/**
 * SchemaError —— 这个类描述的是表单结构里的一个节点。说白了就是字段、规则这些配置在 Java 这边的映射。
 */
public class SchemaError {

    private String path;
    private String message;
}
