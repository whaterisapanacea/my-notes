package com.hsxa.form.validation;

import com.fasterxml.jackson.databind.JsonNode;
import com.hsxa.form.form.schema.FieldSchema;
import com.hsxa.form.form.schema.FormSchema;
import com.hsxa.form.form.schema.ValidationRule;
import com.hsxa.form.validation.model.ValidationError;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;

/** 消费前后端共享用例集 validation-cases.json。 */
class ValidationCasesTest {

    @Test
    void allSharedCasesPass() throws Exception {
        JsonNode root;
        try (InputStream input = new ClassPathResource("validation-cases.json").getInputStream()) {
            root = com.hsxa.form.common.util.JsonUtils.MAPPER.readTree(input);
        }
        int failures = 0;
        for (JsonNode testCase : root.path("cases")) {
            FormSchema schema = new FormSchema();
            JsonNode fieldNode = testCase.path("field");
            FieldSchema field = com.hsxa.form.common.util.JsonUtils.MAPPER
                    .treeToValue(fieldNode, FieldSchema.class);
            field.setValidators(new ArrayList<>());
            for (JsonNode ruleNode : testCase.path("rules")) {
                ValidationRule rule = com.hsxa.form.common.util.JsonUtils.MAPPER
                        .treeToValue(ruleNode, ValidationRule.class);
                field.getValidators().add(rule);
            }
            List<FieldSchema> fields = new ArrayList<>();
            fields.add(field);
            for (JsonNode aux : testCase.path("auxFields")) {
                fields.add(com.hsxa.form.common.util.JsonUtils.MAPPER.treeToValue(aux, FieldSchema.class));
            }
            schema.setFields(fields);
            Map<String, Object> values = new HashMap<>();
            testCase.path("values").fields().forEachRemaining(entry ->
                    values.put(entry.getKey(), com.hsxa.form.common.util.JsonUtils.MAPPER
                            .convertValue(entry.getValue(), Object.class)));
            int expected = testCase.path("expectedErrors").asInt();
            List<ValidationError> errors = ValidationEngine.validate(schema, values);
            if (errors.size() != expected) {
                failures++;
                System.err.println(testCase.path("caseId").asText() + " " + testCase.path("name").asText()
                        + " expected=" + expected + " actual=" + errors.size()
                        + " messages=" + errors.stream().map(ValidationError::getMessage).toList());
            }
        }
        assertEquals(0, failures, "共享校验用例存在不一致");
    }
}
