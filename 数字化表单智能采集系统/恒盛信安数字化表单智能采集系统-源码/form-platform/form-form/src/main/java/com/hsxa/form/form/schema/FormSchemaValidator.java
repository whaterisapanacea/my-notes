package com.hsxa.form.form.schema;

import com.fasterxml.jackson.databind.JsonNode;
import com.hsxa.form.common.util.JsonUtils;
import org.springframework.expression.Expression;
import org.springframework.expression.ExpressionParser;
import org.springframework.expression.spel.standard.SpelExpressionParser;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

/**
 * FormSchema 结构校验与发布前校验。任何错误只收集，不抛异常，便于一次返回全部问题。
 */
@Component
/**
 * FormSchemaValidator —— Schema 相关的定义类，字段跟前端那份 DSL 是对着的。改之前两头都得看一眼，不然前后端对不上。
 */
public class FormSchemaValidator {

    public static final int MAX_SCHEMA_BYTES = 1024 * 1024;
    private static final Pattern KEY_PATTERN = Pattern.compile("^[A-Za-z][A-Za-z0-9_]{0,63}$");
    private static final Pattern SAFE_EXPRESSION = Pattern.compile("^[^@#$`\\\\]*$");
    private static final ExpressionParser EXPRESSION_PARSER = new SpelExpressionParser();

    // 校验的时候不抛异常，错误一条条攒起来一起返回
    // 这么干是为了让用户一次看到所有问题，不用改一个刷一次
    public List<SchemaError> validate(String schemaJson) {
        List<SchemaError> cuoWuLieBiao = new ArrayList<>();
        if (!StringUtils.hasText(schemaJson)) {
            cuoWuLieBiao.add(new SchemaError("schema", "Schema 不能为空"));
            return cuoWuLieBiao;
        }
        if (schemaJson.getBytes(StandardCharsets.UTF_8).length > MAX_SCHEMA_BYTES) {
            cuoWuLieBiao.add(new SchemaError("schema", "Schema 超过 1MB，请拆分表单"));
            return cuoWuLieBiao;
        }

        FormSchema moBan;
        try {
            moBan = JsonUtils.fromJson(schemaJson, FormSchema.class);
        } catch (Exception cuoWu) {
            cuoWuLieBiao.add(new SchemaError("schema", "Schema 不是合法 JSON"));
            return cuoWuLieBiao;
        }
        if (moBan == null) {
            cuoWuLieBiao.add(new SchemaError("schema", "Schema 不能为空"));
            return cuoWuLieBiao;
        }
        if (!StringUtils.hasText(moBan.getSchemaVersion())) {
            cuoWuLieBiao.add(new SchemaError("schemaVersion", "缺少 schemaVersion"));
        }
        if (!StringUtils.hasText(moBan.getTitle())) {
            cuoWuLieBiao.add(new SchemaError("title", "表单标题不能为空"));
        }
        if (moBan.getFields() == null || moBan.getFields().isEmpty()) {
            cuoWuLieBiao.add(new SchemaError("fields", "表单至少需要一个字段"));
            return cuoWuLieBiao;
        }

        // id 和 key 都得唯一，key 还另存一份方便后面查引用
        Set<String> idJiHe = new HashSet<>();
        Set<String> keyJiHe = new HashSet<>();
        Map<String, FieldSchema> keyDuiZhao = new LinkedHashMap<>();
        walkFields(moBan.getFields(), "fields", idJiHe, keyJiHe, keyDuiZhao, cuoWuLieBiao);
        checkReferences(moBan.getFields(), keyDuiZhao, cuoWuLieBiao);
        return cuoWuLieBiao;
    }

    public List<SchemaError> validateForPublish(String schemaJson) {
        List<SchemaError> cuoWuLieBiao = new ArrayList<>(validate(schemaJson));
        if (!cuoWuLieBiao.isEmpty()) {
            return cuoWuLieBiao;
        }

        // 基础校验过了再看发布要求，比如选项字段必须有选项
        FormSchema moBan = JsonUtils.fromJson(schemaJson, FormSchema.class);
        List<FieldSchema> shuJuZiDuan = dataFields(moBan.getFields());
        if (shuJuZiDuan.isEmpty()) {
            cuoWuLieBiao.add(new SchemaError("fields", "表单至少需要一个数据字段"));
        }
        for (FieldSchema ziDuan : shuJuZiDuan) {
            if (!StringUtils.hasText(ziDuan.getLabel())) {
                cuoWuLieBiao.add(new SchemaError("fields." + ziDuan.getKey(), "字段标签不能为空"));
            }
            if (FormSchemaTypes.OPTION_TYPES.contains(ziDuan.getType())) {
                JsonNode xuanXiang = ziDuan.getProps() == null ? null : ziDuan.getProps().get("options");
                if (xuanXiang == null || !xuanXiang.isArray() || xuanXiang.isEmpty()) {
                    cuoWuLieBiao.add(new SchemaError("fields." + ziDuan.getKey(), "选项字段必须配置选项"));
                }
            }
            if (ziDuan.isSubform() && ziDuan.safeChildren().isEmpty()) {
                cuoWuLieBiao.add(new SchemaError("fields." + ziDuan.getKey(), "子表单至少需要一个子字段"));
            }
        }
        return cuoWuLieBiao;
    }

    private void walkFields(List<FieldSchema> ziDuanLieBiao, String luJing, Set<String> idJiHe, Set<String> keyJiHe,
                            Map<String, FieldSchema> keyDuiZhao, List<SchemaError> cuoWuLieBiao) {
        if (ziDuanLieBiao == null) {
            return;
        }

        // 一层层往下走，容器类型还要把 children 再递归一遍
        for (int suYin = 0; suYin < ziDuanLieBiao.size(); suYin++) {
            FieldSchema ziDuan = ziDuanLieBiao.get(suYin);
            String ziDuanLuJing = luJing + "[" + suYin + "]";
            if (ziDuan == null) {
                cuoWuLieBiao.add(new SchemaError(ziDuanLuJing, "字段不能为空"));
                continue;
            }
            if (!StringUtils.hasText(ziDuan.getId())) {
                cuoWuLieBiao.add(new SchemaError(ziDuanLuJing + ".id", "字段 id 不能为空"));
            } else if (!idJiHe.add(ziDuan.getId())) {
                cuoWuLieBiao.add(new SchemaError(ziDuanLuJing + ".id", "字段 id 重复：" + ziDuan.getId()));
            }
            if (!StringUtils.hasText(ziDuan.getType()) || !FormSchemaTypes.SUPPORTED_TYPES.contains(ziDuan.getType())) {
                cuoWuLieBiao.add(new SchemaError(ziDuanLuJing + ".type", "不支持的组件类型：" + ziDuan.getType()));
            }
            if (StringUtils.hasText(ziDuan.getKey())) {
                if (!KEY_PATTERN.matcher(ziDuan.getKey()).matches()) {
                    cuoWuLieBiao.add(new SchemaError(ziDuanLuJing + ".key",
                            "字段 key 只能由字母、数字、下划线组成且以字母开头，长度 ≤64"));
                } else if (!keyJiHe.add(ziDuan.getKey())) {
                    cuoWuLieBiao.add(new SchemaError(ziDuanLuJing + ".key", "字段 key 重复：" + ziDuan.getKey()));
                } else {
                    keyDuiZhao.put(ziDuan.getKey(), ziDuan);
                }
            } else if (!ziDuan.isLayout()) {
                cuoWuLieBiao.add(new SchemaError(ziDuanLuJing + ".key", "数据字段必须配置 key"));
            }
            if (ziDuan.getWidth() != null && (ziDuan.getWidth() < 1 || ziDuan.getWidth() > 24)) {
                cuoWuLieBiao.add(new SchemaError(ziDuanLuJing + ".width", "字段宽度必须在 1~24 之间"));
            }
            validateValidators(ziDuan, ziDuanLuJing, cuoWuLieBiao);
            validateExpression(ziDuan.getFormula(), ziDuanLuJing + ".formula", cuoWuLieBiao);
            if (FormSchemaTypes.CONTAINER_TYPES.contains(ziDuan.getType())) {
                walkFields(ziDuan.getChildren(), ziDuanLuJing + ".children", idJiHe, keyJiHe, keyDuiZhao, cuoWuLieBiao);
            }
        }
    }

    private void validateValidators(FieldSchema ziDuan, String ziDuanLuJing, List<SchemaError> cuoWuLieBiao) {
        List<ValidationRule> yanZhengQiLieBiao = ziDuan.safeValidators();
        for (int suYin = 0; suYin < yanZhengQiLieBiao.size(); suYin++) {
            ValidationRule guiZe = yanZhengQiLieBiao.get(suYin);
            String guiZeLuJing = ziDuanLuJing + ".validators[" + suYin + "]";
            if (guiZe == null || !StringUtils.hasText(guiZe.getType())) {
                cuoWuLieBiao.add(new SchemaError(guiZeLuJing, "校验规则缺少 type"));
                continue;
            }
            if (!FormSchemaTypes.VALIDATOR_TYPES.contains(guiZe.getType())) {
                cuoWuLieBiao.add(new SchemaError(guiZeLuJing, "不支持的校验类型：" + guiZe.getType()));
            }
            if (!StringUtils.hasText(guiZe.getMessage())) {
                cuoWuLieBiao.add(new SchemaError(guiZeLuJing + ".message", "校验规则必须配置提示信息"));
            }

            // 正则规则得能编译通过，不然线上直接抛异常
            if ("pattern".equals(guiZe.getType())) {
                String zhengZe = guiZe.stringParam("pattern");
                if (!StringUtils.hasText(zhengZe)) {
                    cuoWuLieBiao.add(new SchemaError(guiZeLuJing + ".pattern", "正则校验缺少 pattern"));
                } else {
                    try {
                        Pattern.compile(zhengZe);
                    } catch (Exception cuoWu) {
                        cuoWuLieBiao.add(new SchemaError(guiZeLuJing + ".pattern", "正则表达式不合法"));
                    }
                }
            }
            if ("expression".equals(guiZe.getType())) {
                validateExpression(guiZe.stringParam("expression"), guiZeLuJing + ".expression", cuoWuLieBiao);
            }
            if ("length".equals(guiZe.getType()) || "numberRange".equals(guiZe.getType())) {
                Integer zuiXiao = guiZe.intParam("min");
                Integer zuiDa = guiZe.intParam("max");
                if (zuiXiao != null && zuiDa != null && zuiXiao > zuiDa) {
                    cuoWuLieBiao.add(new SchemaError(guiZeLuJing, "min 不能大于 max"));
                }
            }
            if ("compare".equals(guiZe.getType()) && !StringUtils.hasText(guiZe.stringParam("otherField"))) {
                cuoWuLieBiao.add(new SchemaError(guiZeLuJing + ".otherField", "比较校验缺少 otherField"));
            }
        }
    }

    private void validateExpression(String biaoDaShi, String luJing, List<SchemaError> cuoWuLieBiao) {
        if (!StringUtils.hasText(biaoDaShi)) {
            return;
        }

        // 先过一遍黑名单字符，再交给 SpEL 解析
        // 正则拦得死一点，别让人写进危险表达式
        if (!SAFE_EXPRESSION.matcher(biaoDaShi).matches()) {
            cuoWuLieBiao.add(new SchemaError(luJing, "表达式包含不允许的字符"));
            return;
        }
        try {
            Expression jieXiJieGuo = EXPRESSION_PARSER.parseExpression(biaoDaShi);
            if (jieXiJieGuo == null) {
                cuoWuLieBiao.add(new SchemaError(luJing, "表达式不合法"));
            }
        } catch (Exception cuoWu) {
            cuoWuLieBiao.add(new SchemaError(luJing, "表达式不合法：" + cuoWu.getMessage()));
        }
    }

    private void checkReferences(List<FieldSchema> ziDuanLieBiao, Map<String, FieldSchema> keyDuiZhao,
                                 List<SchemaError> cuoWuLieBiao) {
        for (FieldSchema ziDuan : ziDuanLieBiao) {
            if (ziDuan == null) {
                continue;
            }

            // 显示条件和校验条件里引用的字段必须真的存在
            // 以前引用写错了页面直接不显示，还查不出原因，所以加了这个检查
            if (ziDuan.getShowWhen() != null) {
                String yinYong = ziDuan.getShowWhen().path("field").asText(null);
                if (StringUtils.hasText(yinYong) && !keyDuiZhao.containsKey(yinYong)) {
                    cuoWuLieBiao.add(new SchemaError("fields." + ziDuan.getKey() + ".showWhen",
                            "显示条件引用的字段不存在：" + yinYong));
                }
            }
            for (ValidationRule guiZe : ziDuan.safeValidators()) {
                if (guiZe.getCondition() != null) {
                    JsonNode tiaoJian = JsonUtils.readTree(JsonUtils.toJson(guiZe.getCondition()));
                    String yinYong = tiaoJian.path("field").asText(null);
                    if (StringUtils.hasText(yinYong) && !keyDuiZhao.containsKey(yinYong)) {
                        cuoWuLieBiao.add(new SchemaError("fields." + ziDuan.getKey() + ".validators",
                                "条件校验引用的字段不存在：" + yinYong));
                    }
                }
                if ("compare".equals(guiZe.getType())) {
                    String lingYiZiDuan = guiZe.stringParam("otherField");
                    if (StringUtils.hasText(lingYiZiDuan) && !keyDuiZhao.containsKey(lingYiZiDuan)) {
                        cuoWuLieBiao.add(new SchemaError("fields." + ziDuan.getKey() + ".validators",
                                "比较字段不存在：" + lingYiZiDuan));
                    }
                }
            }
            if (FormSchemaTypes.CONTAINER_TYPES.contains(ziDuan.getType())) {
                checkReferences(ziDuan.safeChildren(), keyDuiZhao, cuoWuLieBiao);
            }
        }
    }

    public List<FieldSchema> dataFields(List<FieldSchema> ziDuanLieBiao) {
        List<FieldSchema> jieGuo = new ArrayList<>();
        if (ziDuanLieBiao == null) {
            return jieGuo;
        }
        for (FieldSchema ziDuan : ziDuanLieBiao) {
            if (ziDuan == null || ziDuan.isLayout()) {
                continue;
            }
            // 子表单也算数据字段，虽然它肚子里还有一层
            if (ziDuan.isSubform()) {
                jieGuo.add(ziDuan);
            } else {
                jieGuo.add(ziDuan);
            }
        }
        return jieGuo;
    }

    public Map<String, FieldSchema> fieldMap(FormSchema moBan) {
        Map<String, FieldSchema> ziDuanBiao = new LinkedHashMap<>();
        collectFields(moBan.getFields(), ziDuanBiao);
        return ziDuanBiao;
    }

    private void collectFields(List<FieldSchema> ziDuanLieBiao, Map<String, FieldSchema> ziDuanBiao) {
        if (ziDuanLieBiao == null) {
            return;
        }
        for (FieldSchema ziDuan : ziDuanLieBiao) {
            if (ziDuan == null) {
                continue;
            }
            if (StringUtils.hasText(ziDuan.getKey()) && !ziDuan.isLayout()) {
                ziDuanBiao.put(ziDuan.getKey(), ziDuan);
            }
            if (FormSchemaTypes.CONTAINER_TYPES.contains(ziDuan.getType())) {
                collectFields(ziDuan.safeChildren(), ziDuanBiao);
            }
        }
    }

    public int countDataFields(String schemaJson) {
        try {
            FormSchema moBan = JsonUtils.fromJson(schemaJson, FormSchema.class);
            return moBan == null ? 0 : fieldMap(moBan).size();
        } catch (Exception cuoWu) {
            // 解析不出来就当 0 个，别把调用方搞崩
            return 0;
        }
    }
}
