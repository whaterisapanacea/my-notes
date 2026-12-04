package com.hsxa.form.validation;

import org.springframework.context.expression.MapAccessor;
import org.springframework.expression.Expression;
import org.springframework.expression.ParseException;
import org.springframework.expression.TypeLocator;
import org.springframework.expression.spel.ast.Literal;
import org.springframework.expression.spel.ast.Operator;
import org.springframework.expression.spel.ast.PropertyOrFieldReference;
import org.springframework.expression.spel.standard.SpelExpressionParser;
import org.springframework.expression.spel.support.StandardEvaluationContext;
import org.springframework.expression.spel.SpelNode;

import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 受限表达式引擎。先用 AST 白名单过一遍，再用最小上下文求值。
 *
 * 说人话就是：只让用户写字段引用、字面量、加减乘除、比较和逻辑运算。
 * 方法调用、属性链、类型引用、赋值这些统统不给，毕竟表达式是用户配的，
 * 真放开了等于把服务器交出去。
 */
public final class ExpressionEngine {

    // 这个白名单是一个字符都不能动的，Spring 的 AST 节点类名就长这样
    // 之前我想着自己写个正则过滤，后来发现根本挡不住，还是老老实实看 AST 吧
    private static final Set<String> ALLOWED_OPERATORS = Set.of(
            "OpPlus", "OpMinus", "OpMultiply", "OpDivide", "OpModulus",
            "OpEQ", "OpNE", "OpLT", "OpLE", "OpGT", "OpGE",
            "OpAnd", "OpOr", "OpNot", "OpBetween");

    private static final SpelExpressionParser PARSER = new SpelExpressionParser();

    private ExpressionEngine() {
        // 工具类，不对外 new
    }

    /**
     * 校验表达式语法与安全性，返回错误说明；合法时返回 null。
     */
    public static String check(String expression, Set<String> allowedFields) {
        if (expression == null || expression.isBlank()) {
            return "表达式不能为空";
        }

        // 1000 个字符已经很长了，正常表单表达式写不到这么多，防一手
        if (expression.length() > 1000) {
            return "表达式长度不能超过 1000 个字符";
        }

        try {
            Expression jieXiHou = PARSER.parseExpression(expression);

            // getAST 得强转一下，接口里没这个方法，Spring 实现类才有
            org.springframework.expression.spel.standard.SpelExpression spelBiaoDaShi =
                    (org.springframework.expression.spel.standard.SpelExpression) jieXiHou;
            SpelNode jieDian = spelBiaoDaShi.getAST();

            return jiaoYanJieDian(jieDian, allowedFields);
        } catch (ParseException ex) {
            // 语法错误就别把底层异常抛给用户了，他们看不懂，统一一句话
            return "表达式语法错误";
        }
    }

    public static Object evaluate(String expression, Map<String, Object> values, Set<String> allowedFields) {
        String cuoWu = check(expression, allowedFields);
        if (cuoWu != null) {
            throw new IllegalArgumentException(cuoWu);
        }

        Expression jieXiHou = PARSER.parseExpression(expression);

        // 上下文只给 values，别的啥都不给，最小权限
        StandardEvaluationContext shangXiaWen = new StandardEvaluationContext(values);
        shangXiaWen.setPropertyAccessors(List.of(new MapAccessor()));

        // 方法解析器清空，这样 .getClass() 之类的就调不了了
        shangXiaWen.setMethodResolvers(List.of());

        // 类型引用也禁掉，T(java.lang.Runtime) 这种是经典漏洞
        TypeLocator juJueLeiXing = new TypeLocator() {
            @Override
            public Class<?> findType(String typeName) {
                throw new IllegalArgumentException("表达式禁止引用类型");
            }
        };
        shangXiaWen.setTypeLocator(juJueLeiXing);

        return jieXiHou.getValue(shangXiaWen);
    }

    public static boolean evaluateBoolean(String expression, Map<String, Object> values,
                                          Set<String> allowedFields) {
        Object jieGuo = evaluate(expression, values, allowedFields);

        if (!(jieGuo instanceof Boolean)) {
            throw new IllegalArgumentException("表达式结果必须为布尔值");
        }
        Boolean buErZhi = (Boolean) jieGuo;
        return buErZhi;
    }

    private static String jiaoYanJieDian(SpelNode jieDian, Set<String> yunXuZiDuan) {
        if (jieDian == null) {
            return null;
        }

        String jieDianMing = jieDian.getClass().getSimpleName();

        // 字段引用：名字必须在允许列表里，不然就是越界访问
        if (jieDian instanceof PropertyOrFieldReference) {
            PropertyOrFieldReference yinYong = (PropertyOrFieldReference) jieDian;
            String ziDuanMing = yinYong.getName();
            if (ziDuanMing == null || !yunXuZiDuan.contains(ziDuanMing)) {
                return "表达式引用了未定义的字段：" + ziDuanMing;
            }
            return null;
        }

        // 字面量随便用，数字、字符串、true/false 都算
        if (jieDian instanceof Literal) {
            return null;
        }

        if (jieDian instanceof Operator) {
            if (!ALLOWED_OPERATORS.contains(jieDianMing)) {
                return "表达式包含不支持的运算符：" + jieDianMing;
            }
        } else {
            // 不是字段、不是字面量、也不是运算符，那就是方法调用之类的，直接拒
            return "表达式包含禁止的语法：" + jieDianMing;
        }

        // 递归检查孩子节点，有一个不合法就整体不合法
        for (int xuHao = 0; xuHao < jieDian.getChildCount(); xuHao++) {
            String ziCuoWu = jiaoYanJieDian(jieDian.getChild(xuHao), yunXuZiDuan);
            if (ziCuoWu != null) {
                return ziCuoWu;
            }
        }

        return null;
    }
}
