package com.hsxa.form.validation;

import com.hsxa.form.form.schema.FieldSchema;
import com.hsxa.form.form.schema.FormSchema;
import com.hsxa.form.form.schema.FormSchemaTypes;
import com.hsxa.form.form.schema.ValidationRule;
import com.hsxa.form.validation.model.ValidationError;

import java.math.BigDecimal;
import java.net.URI;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Date;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.regex.PatternSyntaxException;

/**
 * 服务端校验引擎。前端那份 FormSchema 规则 DSL 原样搬过来，确定性规则直接拦提交。
 *
 * 这块代码看着长，其实一大半都是各种小工具方法。我一开始想抽成好几个类的，
 * 后来发现抽出去反而绕，就全堆这一个文件里了。先这么写着，能用就行。
 */
public final class ValidationEngine {

    // 下面几个正则是跟前端对过的，别随手改，改一个地方前端后端就对不上了
    private static final Pattern EMAIL = Pattern.compile("^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$");
    private static final Pattern PHONE = Pattern.compile("^1[3-9]\\d{9}$");
    private static final Pattern POSTAL = Pattern.compile("^\\d{6}$");
    private static final Pattern ID_CARD = Pattern.compile("^\\d{17}[\\dXx]$");

    // 消息模板里 {xxx} 这种占位符，就靠这个抠出来
    private static final Pattern PLACEHOLDER = Pattern.compile("\\{([^}]+)}");

    // 自定义校验器是业务那边注册进来的，key 就是 validatorId
    private static final Map<String, CustomValidator> CUSTOM_VALIDATORS = new HashMap<>();

    private ValidationEngine() {
        // 工具类，不给 new。虽然我见过有人 new 了也能跑，但没必要
    }

    public interface CustomValidator {
        boolean valid(Map<String, Object> values, Object value, ValidationRule rule);
    }

    public static void register(String validatorId, CustomValidator validator) {
        // 注册就是往 map 里塞，重复注册会覆盖，这个行为先留着
        CUSTOM_VALIDATORS.put(validatorId, validator);
    }

    public static List<ValidationError> validate(FormSchema schema, Map<String, Object> values) {
        return validate(schema, values, new ValidationContext());
    }

    public static List<ValidationError> validate(FormSchema schema, Map<String, Object> values,
                                                 ValidationContext context) {
        List<ValidationError> cuoWuLieBiao = new ArrayList<>();

        // schema 都没有，那还校验个啥，直接返回空列表完事
        if (schema == null || schema.getFields() == null) {
            return cuoWuLieBiao;
        }

        // values 可能是 null，这里先兜一下，不然后面 get 会炸
        Map<String, Object> anQuanZhi;
        if (values == null) {
            anQuanZhi = Map.of();
        } else {
            anQuanZhi = values;
        }

        // 先把允许出现的字段 key 收集起来，表达式校验那边要用
        Set<String> yunXuZiDuan = shouJiZiDuanKey(schema.getFields());

        // 真正的校验从这儿开始，prefix 一开始是 null，因为还没有进子表单
        yanZhengZiDuanLieBiao(schema.getFields(), anQuanZhi, null, yunXuZiDuan, context, cuoWuLieBiao);
        return cuoWuLieBiao;
    }

    /** 展平可产生数据的字段（不含布局组件），子表单自身作为 JSON 字段返回。 */
    public static List<FieldSchema> dataFields(FormSchema schema) {
        List<FieldSchema> jieGuo = new ArrayList<>();
        if (schema == null) {
            return jieGuo;
        }
        shouJiShuJuZiDuan(schema.getFields(), jieGuo);
        return jieGuo;
    }

    private static void shouJiShuJuZiDuan(List<FieldSchema> ziDuanLieBiao, List<FieldSchema> jieGuo) {
        if (ziDuanLieBiao == null) {
            return;
        }
        for (FieldSchema ziDuan : ziDuanLieBiao) {
            if (ziDuan == null || ziDuan.getKey() == null) {
                continue;
            }
            if (ziDuan.isLayout()) {
                // 布局组件本身不存数据，但它的孩子可能是真字段，得钻进去
                shouJiShuJuZiDuan(ziDuan.safeChildren(), jieGuo);
            } else {
                jieGuo.add(ziDuan);
            }
        }
    }

    public static boolean hasBlockingErrors(List<ValidationError> errors) {
        if (errors == null) {
            return false;
        }

        // 原来这里用 stream 一行写完的，后来想想还是 for 循环看着踏实
        // warning 不算阻断，其他级别都算
        for (ValidationError cuoWu : errors) {
            if (!"warning".equalsIgnoreCase(cuoWu.getSeverity())) {
                return true;
            }
        }
        return false;
    }

    private static void yanZhengZiDuanLieBiao(List<FieldSchema> ziDuanLieBiao, Map<String, Object> zhiJi,
                                              String qianZhui, Set<String> yunXuZiDuan,
                                              ValidationContext shangXiaWen,
                                              List<ValidationError> cuoWuLieBiao) {
        if (ziDuanLieBiao == null) {
            return;
        }
        for (FieldSchema ziDuan : ziDuanLieBiao) {
            if (ziDuan == null || ziDuan.getKey() == null) {
                continue;
            }

            // showWhen 不满足就整个字段跳过，连必填都不管，这是跟前端说好的
            Object xianShiTiaoJian = ziDuan.getShowWhen();
            if (xianShiTiaoJian != null && !ConditionEvaluator.matches(xianShiTiaoJian, zhiJi)) {
                continue;
            }

            String luJing;
            if (qianZhui == null) {
                luJing = ziDuan.getKey();
            } else {
                luJing = qianZhui + "." + ziDuan.getKey();
            }

            // 子表单单独走一套，里面每一行都要当一个小 values 再校验一遍
            if ("subform".equals(ziDuan.getType())) {
                yanZhengZiBiaoDan(ziDuan, zhiJi, luJing, shangXiaWen, cuoWuLieBiao);
                continue;
            }

            if (!ziDuan.isLayout()) {
                yanZhengDanGeZiDuan(ziDuan, zhiJi, luJing, yunXuZiDuan, shangXiaWen, cuoWuLieBiao);
            }

            // 布局组件自己没值，但孩子还得接着校验
            yanZhengZiDuanLieBiao(ziDuan.safeChildren(), zhiJi, luJing, yunXuZiDuan, shangXiaWen, cuoWuLieBiao);
        }
    }

    private static void yanZhengZiBiaoDan(FieldSchema ziDuan, Map<String, Object> zhiJi, String luJing,
                                          ValidationContext shangXiaWen, List<ValidationError> cuoWuLieBiao) {
        Object yuanShi = zhiJi.get(ziDuan.getKey());

        // 不是 List 就当没填，直接不管了。前端有时候会传 null 或者空字符串
        if (!(yuanShi instanceof List)) {
            return;
        }
        List<?> hangLieBiao = (List<?>) yuanShi;

        // 每一行的字段范围就是子表单自己的孩子，跟外层没关系
        Set<String> hangZiDuan = shouJiZiDuanKey(ziDuan.safeChildren());

        for (int i = 0; i < hangLieBiao.size(); i++) {
            Object hang = hangLieBiao.get(i);
            if (!(hang instanceof Map)) {
                continue;
            }
            Map<?, ?> hangMap = (Map<?, ?>) hang;

            // 行的 key 可能是各种类型，统一转成字符串，不然后面 get 对不上
            Map<String, Object> hangZhi = new HashMap<>();
            for (Map.Entry<?, ?> entry : hangMap.entrySet()) {
                hangZhi.put(String.valueOf(entry.getKey()), entry.getValue());
            }

            String hangLuJing = luJing + "[" + i + "]";
            yanZhengZiDuanLieBiao(ziDuan.safeChildren(), hangZhi, hangLuJing, hangZiDuan,
                    shangXiaWen, cuoWuLieBiao);
        }
    }

    private static void yanZhengDanGeZiDuan(FieldSchema ziDuan, Map<String, Object> zhiJi, String luJing,
                                            Set<String> yunXuZiDuan, ValidationContext shangXiaWen,
                                            List<ValidationError> cuoWuLieBiao) {
        String ziDuanKey = ziDuan.getKey();
        Object zhi = zhiJi.get(ziDuanKey);

        // required 这个属性是单独的，不在 validators 里，所以这里给它现造一条规则
        // 别问为啥不统一，问就是历史原因，前端也是这么处理的
        if (Boolean.TRUE.equals(ziDuan.getRequired())) {
            ValidationRule linShiGuiZe = new ValidationRule();
            linShiGuiZe.setId("required_" + ziDuanKey);
            linShiGuiZe.setType("required");
            linShiGuiZe.setSeverity("error");
            if (ziDuan.getLabel() == null) {
                linShiGuiZe.setMessage("此项为必填");
            } else {
                linShiGuiZe.setMessage(ziDuan.getLabel() + "为必填");
            }
            jianChaGuiZe(linShiGuiZe, ziDuan, zhi, zhiJi, luJing, yunXuZiDuan, shangXiaWen, cuoWuLieBiao);
        }

        // 正常的规则一条一条过
        for (ValidationRule guiZe : ziDuan.safeValidators()) {
            jianChaGuiZe(guiZe, ziDuan, zhi, zhiJi, luJing, yunXuZiDuan, shangXiaWen, cuoWuLieBiao);
        }
    }

    private static void jianChaGuiZe(ValidationRule guiZe, FieldSchema ziDuan, Object zhi,
                                     Map<String, Object> zhiJi, String luJing, Set<String> yunXuZiDuan,
                                     ValidationContext shangXiaWen, List<ValidationError> cuoWuLieBiao) {
        if (guiZe == null || guiZe.getType() == null) {
            return;
        }

        // 规则自己也可能带条件，条件不成立这条规则就当不存在
        if (!ConditionEvaluator.matches(guiZe.getCondition(), zhiJi)) {
            return;
        }

        String yanZhongChengDu;
        if (guiZe.getSeverity() == null) {
            yanZhongChengDu = "error";
        } else {
            yanZhongChengDu = guiZe.getSeverity().toLowerCase();
        }

        boolean tongGuo;
        // 当前规则放 ThreadLocal，是因为下面那些小方法都懒得加参数
        // 我知道这不是什么优雅写法，但改起来省事，先这样
        CURRENT_RULE.set(guiZe);
        try {
            tongGuo = zhiXingGuiZe(guiZe.getType(), ziDuan, zhi, zhiJi, yunXuZiDuan, shangXiaWen);
        } catch (IllegalArgumentException ex) {
            // 参数有问题就算没通过，别把异常往外抛，不然一个字段坏了整张表单都提交不了
            tongGuo = false;
        } finally {
            CURRENT_RULE.remove();
        }

        if (!tongGuo) {
            String guiZeId;
            if (guiZe.getId() == null) {
                guiZeId = guiZe.getType();
            } else {
                guiZeId = guiZe.getId();
            }
            ValidationError cuoWu = new ValidationError(ziDuan.getKey(), luJing, guiZeId,
                    geShiHuaXiaoXi(guiZe.getMessage(), ziDuan, guiZe), yanZhongChengDu);
            cuoWuLieBiao.add(cuoWu);
        }
    }

    private static boolean zhiXingGuiZe(String leiXing, FieldSchema ziDuan, Object zhi,
                                        Map<String, Object> zhiJi, Set<String> yunXuZiDuan,
                                        ValidationContext shangXiaWen) {
        // 这里就是那 19 类规则的分发。原来是个 switch 表达式，我改成 if 了
        // 不是 switch 不好，是我看着一长串箭头有点晕，这样一行一行反而清楚
        if ("required".equals(leiXing)) {
            return !ConditionEvaluator.isEmpty(zhi);
        }
        if ("length".equals(leiXing)) {
            return yanZhengChangDu(zhi);
        }
        if ("numberRange".equals(leiXing)) {
            return yanZhengShuZhiFanWei(zhi);
        }
        if ("pattern".equals(leiXing)) {
            return yanZhengZhengZe(zhi);
        }
        if ("email".equals(leiXing)) {
            return isEmpty(zhi) || EMAIL.matcher(String.valueOf(zhi)).matches();
        }
        if ("phone".equals(leiXing)) {
            return isEmpty(zhi) || PHONE.matcher(String.valueOf(zhi)).matches();
        }
        if ("idCard".equals(leiXing)) {
            return isEmpty(zhi) || shiFouHeFaShenFenZheng(String.valueOf(zhi));
        }
        if ("url".equals(leiXing)) {
            return isEmpty(zhi) || shiFouHeFaLianJie(String.valueOf(zhi));
        }
        if ("postalCode".equals(leiXing)) {
            return isEmpty(zhi) || POSTAL.matcher(String.valueOf(zhi)).matches();
        }
        if ("dateRange".equals(leiXing)) {
            return isEmpty(zhi) || yanZhengRiQiFanWei(zhi);
        }
        if ("timeRange".equals(leiXing)) {
            return isEmpty(zhi) || yanZhengShiJianFanWei(zhi);
        }
        if ("fileType".equals(leiXing)) {
            return yanZhengWenJianLeiXing(zhi);
        }
        if ("fileSize".equals(leiXing)) {
            return yanZhengWenJianDaXiao(zhi, shangXiaWen);
        }
        if ("fileCount".equals(leiXing)) {
            return yanZhengWenJianShuLiang(zhi);
        }
        if ("unique".equals(leiXing)) {
            return yanZhengWeiYi(ziDuan, zhiJi, shangXiaWen);
        }
        if ("compare".equals(leiXing)) {
            return yanZhengBiJiao(ziDuan, zhi, zhiJi);
        }
        if ("expression".equals(leiXing)) {
            return yanZhengBiaoDaShi(zhiJi, yunXuZiDuan);
        }
        if ("custom".equals(leiXing)) {
            return yanZhengZiDingYi(ziDuan, zhi, zhiJi);
        }
        if ("asyncRemote".equals(leiXing)) {
            // 异步远程校验服务端这轮先放行，真正的结果在提交后由 AI 那边补
            return true;
        }
        // 不认识的类型一律放过，免得新规则上线把老代码搞挂
        return true;
    }

    private static boolean yanZhengChangDu(Object zhi) {
        Integer zuiXiaoZhi = dangQianGuiZe().intParam("min");
        Integer zuiDaZhi = dangQianGuiZe().intParam("max");

        int zuiXiao;
        if (zuiXiaoZhi == null) {
            zuiXiao = 0;
        } else {
            zuiXiao = zuiXiaoZhi;
        }
        int zuiDa;
        if (zuiDaZhi == null) {
            zuiDa = Integer.MAX_VALUE;
        } else {
            zuiDa = zuiDaZhi;
        }

        // 不是字符串就不校验长度，数字有数字自己的规则
        if (!(zhi instanceof CharSequence)) {
            return true;
        }
        CharSequence wenBen = (CharSequence) zhi;

        // 这里用 codePointCount 而不是 length，是因为 emoji 这种字符 length 会算成两个
        // 之前有个表单里有人填了个表情，长度死活对不上，查了半天才想起来这茬
        int changDu = wenBen.toString().codePointCount(0, wenBen.length());
        return changDu >= zuiXiao && changDu <= zuiDa;
    }

    private static boolean yanZhengShuZhiFanWei(Object zhi) {
        BigDecimal shuZhi = zhuanBigDecimal(zhi);
        if (shuZhi == null) {
            return false;
        }

        BigDecimal zuiXiao = zhuanBigDecimal(dangQianGuiZe().param("min"));
        BigDecimal zuiDa = zhuanBigDecimal(dangQianGuiZe().param("max"));

        if (zuiXiao != null && shuZhi.compareTo(zuiXiao) < 0) {
            return false;
        }
        if (zuiDa != null && shuZhi.compareTo(zuiDa) > 0) {
            return false;
        }

        Integer jingDu = dangQianGuiZe().intParam("precision");
        if (jingDu == null) {
            return true;
        }
        return shuZhi.scale() <= jingDu;
    }

    private static boolean yanZhengZhengZe(Object zhi) {
        String zhengZe = dangQianGuiZe().stringParam("pattern");
        if (zhengZe == null) {
            return true;
        }

        // 这两个限制是防正则炸内存的，别删。之前有人写了个灾难性回溯，直接把接口拖死
        if (zhengZe.length() > 500 || String.valueOf(zhi).length() > 10000) {
            return false;
        }

        int biaoZhiWei = 0;
        String biaoZhiWenBen = dangQianGuiZe().stringParam("flags");
        if (biaoZhiWenBen != null) {
            String[] biaoZhiLieBiao = biaoZhiWenBen.split(",");
            for (String yiGeBiaoZhi : biaoZhiLieBiao) {
                String daXieBiaoZhi = yiGeBiaoZhi.trim().toUpperCase(Locale.ROOT);
                if ("CASE_INSENSITIVE".equals(daXieBiaoZhi)) {
                    biaoZhiWei = biaoZhiWei | Pattern.CASE_INSENSITIVE;
                } else if ("MULTILINE".equals(daXieBiaoZhi)) {
                    biaoZhiWei = biaoZhiWei | Pattern.MULTILINE;
                } else if ("DOTALL".equals(daXieBiaoZhi)) {
                    biaoZhiWei = biaoZhiWei | Pattern.DOTALL;
                } else if ("UNICODE_CASE".equals(daXieBiaoZhi)) {
                    biaoZhiWei = biaoZhiWei | Pattern.UNICODE_CASE;
                } else {
                    // 不认识就不加，原来 switch 的 default 也是 0
                    biaoZhiWei = biaoZhiWei | 0;
                }
            }
        }

        try {
            Pattern bianYiHou = Pattern.compile(zhengZe, biaoZhiWei);
            return bianYiHou.matcher(String.valueOf(zhi)).matches();
        } catch (PatternSyntaxException ex) {
            // 正则本身写错了就算没通过，别让脏规则把整个提交搞崩
            return false;
        }
    }

    private static boolean yanZhengRiQiFanWei(Object zhi) {
        LocalDateTime riQi = zhuanRiQiShiJian(zhi);
        if (riQi == null) {
            return false;
        }

        LocalDateTime zuiXiao = zhuanRiQiShiJian(dangQianGuiZe().param("min"));
        LocalDateTime zuiDa = zhuanRiQiShiJian(dangQianGuiZe().param("max"));

        if (zuiXiao != null && riQi.isBefore(zuiXiao)) {
            return false;
        }
        if (zuiDa != null && riQi.isAfter(zuiDa)) {
            return false;
        }

        // maxSpan 是最大跨度天数，得有个参照点，有 min 就按 min 算
        Integer kuaDu = dangQianGuiZe().intParam("maxSpan");
        if (kuaDu == null) {
            return true;
        }
        if (zuiXiao != null && riQi.isAfter(zuiXiao.plusDays(kuaDu))) {
            return false;
        }
        if (zuiDa == null) {
            return true;
        }
        return !riQi.isBefore(zuiDa.minusDays(kuaDu));
    }

    private static boolean yanZhengShiJianFanWei(Object zhi) {
        LocalTime shiJian = zhuanShiJian(zhi);
        if (shiJian == null) {
            return false;
        }

        LocalTime zuiXiao = zhuanShiJian(dangQianGuiZe().param("min"));
        LocalTime zuiDa = zhuanShiJian(dangQianGuiZe().param("max"));

        boolean xiaoYuZuiXiao = zuiXiao != null && shiJian.isBefore(zuiXiao);
        boolean daYuZuiDa = zuiDa != null && shiJian.isAfter(zuiDa);
        return !xiaoYuZuiXiao && !daYuZuiDa;
    }

    private static boolean yanZhengWenJianLeiXing(Object zhi) {
        List<String> kuoZhanMingLieBiao = zhuanZiFuChuanLieBiao(dangQianGuiZe().param("extensions"));

        // 没配扩展名或者压根没传文件，就认为过了
        if (kuoZhanMingLieBiao.isEmpty() || zhi == null) {
            return true;
        }

        List<Map<String, Object>> wenJianLieBiao = zhuanWenJianLieBiao(zhi);
        for (Map<String, Object> wenJian : wenJianLieBiao) {
            // 文件名字段每个地方叫法不一样，name 没有就找 fileName，再没有就看 url
            String wenJianMing = String.valueOf(wenJian.getOrDefault("name",
                    wenJian.getOrDefault("fileName", wenJian.getOrDefault("url", ""))));

            int dianWei = wenJianMing.lastIndexOf('.');
            if (dianWei < 0) {
                return false;
            }
            String kuoZhanMing = wenJianMing.substring(dianWei + 1).toLowerCase(Locale.ROOT);
            if (!kuoZhanMingLieBiao.contains(kuoZhanMing)) {
                return false;
            }
        }
        return true;
    }

    private static boolean yanZhengWenJianDaXiao(Object zhi, ValidationContext shangXiaWen) {
        Long zuiDa = zhuanLong(dangQianGuiZe().param("max"));

        List<Map<String, Object>> wenJianLieBiao = zhuanWenJianLieBiao(zhi);
        for (Map<String, Object> wenJian : wenJianLieBiao) {
            if (zuiDa != null) {
                Long daXiao = zhuanLong(wenJian.get("size"));
                if (daXiao == null || daXiao > zuiDa) {
                    return false;
                }
            }

            // 光看 size 不够，还得确认这个文件真的传上来了，不然就是空手套白狼
            if (!shangXiaWen.fileExists(wenJian)) {
                return false;
            }
        }
        return true;
    }

    private static boolean yanZhengWenJianShuLiang(Object zhi) {
        if (zhi == null) {
            return true;
        }

        int shuLiang = zhuanWenJianLieBiao(zhi).size();
        Integer zuiXiao = dangQianGuiZe().intParam("min");
        Integer zuiDa = dangQianGuiZe().intParam("max");

        if (zuiXiao != null && shuLiang < zuiXiao) {
            return false;
        }
        if (zuiDa != null && shuLiang > zuiDa) {
            return false;
        }
        return true;
    }

    private static boolean yanZhengWeiYi(FieldSchema ziDuan, Map<String, Object> zhiJi,
                                         ValidationContext shangXiaWen) {
        List<String> ziDuanLieBiao = zhuanZiFuChuanLieBiao(dangQianGuiZe().param("fields"));

        // 没配组合字段就只拿当前字段自己比
        if (ziDuanLieBiao.isEmpty()) {
            ziDuanLieBiao = List.of(ziDuan.getKey());
        }

        Map<String, Object> biDuiZhi = new HashMap<>();
        for (String yiGeKey : ziDuanLieBiao) {
            biDuiZhi.put(yiGeKey, zhiJi.get(yiGeKey));
        }

        // uniqueExists 返回 true 表示库里已经有了，所以这里要取反
        return !shangXiaWen.uniqueExists(ziDuan.getKey(), biDuiZhi);
    }

    private static boolean yanZhengBiJiao(FieldSchema ziDuan, Object zhi, Map<String, Object> zhiJi) {
        String lingYiGeZiDuan = dangQianGuiZe().stringParam("field");
        String caoZuoFu = dangQianGuiZe().stringParam("operator");

        // 配置不全就不校验，省得天天报一些莫名其妙的错
        if (lingYiGeZiDuan == null || caoZuoFu == null) {
            return true;
        }

        Object lingYiGeZhi = zhiJi.get(lingYiGeZiDuan);
        return ConditionEvaluator.compare(zhi, caoZuoFu, lingYiGeZhi);
    }

    private static boolean yanZhengBiaoDaShi(Map<String, Object> zhiJi, Set<String> yunXuZiDuan) {
        String biaoDaShi = dangQianGuiZe().stringParam("expression");
        if (biaoDaShi == null) {
            return true;
        }

        // 表达式引擎那边会自己再校验一遍白名单，这里直接调就行
        return ExpressionEngine.evaluateBoolean(biaoDaShi, zhiJi, yunXuZiDuan);
    }

    private static boolean yanZhengZiDingYi(FieldSchema ziDuan, Object zhi, Map<String, Object> zhiJi) {
        String yanZhengQiId = dangQianGuiZe().stringParam("validatorId");

        CustomValidator yanZhengQi = null;
        if (yanZhengQiId != null) {
            yanZhengQi = CUSTOM_VALIDATORS.get(yanZhengQiId);
        }

        // 找不到校验器就当没配，别报错。业务那边有时候会先配规则后注册
        if (yanZhengQi == null) {
            return true;
        }
        return yanZhengQi.valid(zhiJi, zhi, dangQianGuiZe());
    }

    private static String geShiHuaXiaoXi(String xiaoXi, FieldSchema ziDuan, ValidationRule guiZe) {
        if (xiaoXi == null) {
            return "校验未通过";
        }

        Matcher piPeiQi = PLACEHOLDER.matcher(xiaoXi);
        StringBuilder jieGuo = new StringBuilder();

        while (piPeiQi.find()) {
            String zhanWeiKey = piPeiQi.group(1);

            Object tiHuanZhi = guiZe.param(zhanWeiKey);

            // {label} 和 {field} 这两个是内置的，规则参数里没有就从字段上取
            if (tiHuanZhi == null && "label".equals(zhanWeiKey)) {
                tiHuanZhi = ziDuan.getLabel();
            }
            if (tiHuanZhi == null && "field".equals(zhanWeiKey)) {
                tiHuanZhi = ziDuan.getKey();
            }

            String tiHuanWenBen;
            if (tiHuanZhi == null) {
                tiHuanWenBen = "";
            } else {
                tiHuanWenBen = String.valueOf(tiHuanZhi);
            }

            // quoteReplacement 不能省，用户填的内容里要是有 $ 或 \ 会被当成正则组
            piPeiQi.appendReplacement(jieGuo, Matcher.quoteReplacement(tiHuanWenBen));
        }
        piPeiQi.appendTail(jieGuo);
        return jieGuo.toString();
    }

    private static Set<String> shouJiZiDuanKey(List<FieldSchema> ziDuanLieBiao) {
        Set<String> keyLieBiao = new LinkedHashSet<>();
        if (ziDuanLieBiao == null) {
            return keyLieBiao;
        }

        // 这里只收当前这一层的字段，布局组件不算。子表单的 key 自己算一个
        for (FieldSchema ziDuan : ziDuanLieBiao) {
            if (ziDuan != null && ziDuan.getKey() != null && !ziDuan.isLayout()) {
                keyLieBiao.add(ziDuan.getKey());
            }
        }
        return keyLieBiao;
    }

    private static boolean shiFouHeFaShenFenZheng(String shenFenZhengHao) {
        if (!ID_CARD.matcher(shenFenZhengHao).matches()) {
            return false;
        }

        // 身份证最后一位是校验码，加权求和再取模，这个算法网上到处都是
        // 权重和校验码的顺序不能动，我当年抄反过一次，查了一下午
        int[] quanZhong = {7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2};
        char[] jiaoYanMa = {'1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2'};

        int he = 0;
        for (int weiZhi = 0; weiZhi < 17; weiZhi++) {
            he = he + (shenFenZhengHao.charAt(weiZhi) - '0') * quanZhong[weiZhi];
        }

        char zuiHouYiWei = Character.toUpperCase(shenFenZhengHao.charAt(17));
        return jiaoYanMa[he % 11] == zuiHouYiWei;
    }

    private static boolean shiFouHeFaLianJie(String lianJie) {
        try {
            URI uri = URI.create(lianJie.trim());
            String xieYi = uri.getScheme();

            // 只认 http 和 https，ftp 那种老古董就别放进来了
            boolean xieYiOk = "http".equalsIgnoreCase(xieYi) || "https".equalsIgnoreCase(xieYi);
            if (!xieYiOk) {
                return false;
            }

            String zhuJi = uri.getHost();
            return zhuJi != null && !zhuJi.isBlank();
        } catch (IllegalArgumentException ex) {
            // URI.create 遇到乱七八糟的字符串会抛这个，接住就完事
            return false;
        }
    }

    private static BigDecimal zhuanBigDecimal(Object zhi) {
        if (zhi == null) {
            return null;
        }
        if (zhi instanceof BigDecimal) {
            return (BigDecimal) zhi;
        }
        if (zhi instanceof Number) {
            Number shuZi = (Number) zhi;
            return new BigDecimal(shuZi.toString());
        }

        String wenBen = String.valueOf(zhi).trim();

        // 这个正则跟别处保持一致，只认普通的整数和小数，科学计数法不伺候
        if (!wenBen.matches("-?\\d+(\\.\\d+)?")) {
            return null;
        }
        try {
            return new BigDecimal(wenBen);
        } catch (NumberFormatException ex) {
            return null;
        }
    }

    private static Long zhuanLong(Object zhi) {
        if (zhi instanceof Number) {
            Number shuZi = (Number) zhi;
            return shuZi.longValue();
        }
        if (zhi == null) {
            return null;
        }
        try {
            return Long.parseLong(String.valueOf(zhi).trim());
        } catch (NumberFormatException ex) {
            return null;
        }
    }

    private static LocalDateTime zhuanRiQiShiJian(Object zhi) {
        if (zhi instanceof LocalDateTime) {
            return (LocalDateTime) zhi;
        }
        if (zhi instanceof LocalDate) {
            LocalDate riQi = (LocalDate) zhi;
            return riQi.atStartOfDay();
        }
        if (zhi instanceof Date) {
            Date laoRiQi = (Date) zhi;
            // 时区写死上海，因为咱这边业务都在国内，先不搞多时区了
            return LocalDateTime.ofInstant(laoRiQi.toInstant(), ZoneId.of("Asia/Shanghai"));
        }
        if (zhi == null) {
            return null;
        }

        String wenBen = String.valueOf(zhi).trim();
        try {
            // 只有日期没时间的，补个 00:00:00 再解析
            if (wenBen.length() == 10) {
                return LocalDateTime.parse(wenBen + "T00:00:00");
            }
            return LocalDateTime.parse(wenBen);
        } catch (Exception ex) {
            return null;
        }
    }

    private static LocalTime zhuanShiJian(Object zhi) {
        if (zhi instanceof LocalTime) {
            return (LocalTime) zhi;
        }
        if (zhi == null) {
            return null;
        }
        try {
            String wenBen = String.valueOf(zhi).trim();
            // HH:mm 这种补上秒，前端有时候就传个 09:30
            if (wenBen.length() == 5) {
                return LocalTime.parse(wenBen + ":00");
            }
            return LocalTime.parse(wenBen);
        } catch (Exception ex) {
            return null;
        }
    }

    private static List<Map<String, Object>> zhuanWenJianLieBiao(Object zhi) {
        List<Map<String, Object>> jieGuo = new ArrayList<>();
        if (!(zhi instanceof Collection)) {
            return jieGuo;
        }

        Collection<?> yuanShiLieBiao = (Collection<?>) zhi;
        for (Object yiGeYuanSu : yuanShiLieBiao) {
            if (yiGeYuanSu instanceof Map) {
                Map<?, ?> yuanShiMap = (Map<?, ?>) yiGeYuanSu;
                Map<String, Object> kaoBeiMap = new HashMap<>();
                for (Map.Entry<?, ?> entry : yuanShiMap.entrySet()) {
                    kaoBeiMap.put(String.valueOf(entry.getKey()), entry.getValue());
                }
                jieGuo.add(kaoBeiMap);
            } else if (yiGeYuanSu != null) {
                // 有的地方文件就直接传个文件名，这里也兼容一下
                jieGuo.add(Map.of("name", String.valueOf(yiGeYuanSu)));
            }
        }
        return jieGuo;
    }

    private static List<String> zhuanZiFuChuanLieBiao(Object zhi) {
        List<String> jieGuo = new ArrayList<>();

        if (zhi instanceof Collection) {
            Collection<?> yuanShiLieBiao = (Collection<?>) zhi;
            for (Object yiGeYuanSu : yuanShiLieBiao) {
                if (yiGeYuanSu != null) {
                    jieGuo.add(String.valueOf(yiGeYuanSu).trim());
                }
            }
        } else if (zhi != null && !String.valueOf(zhi).isBlank()) {
            // 也支持 "jpg,png,gif" 这种逗号串的写法
            String wenBen = String.valueOf(zhi);
            String[] chaiFenHou = wenBen.split(",");
            for (String yiGeYuanSu : chaiFenHou) {
                if (!yiGeYuanSu.isBlank()) {
                    jieGuo.add(yiGeYuanSu.trim());
                }
            }
        }
        return jieGuo;
    }

    private static boolean isEmpty(Object zhi) {
        // 空值判断统一走 ConditionEvaluator，别在两处各写一套，容易不一致
        return ConditionEvaluator.isEmpty(zhi);
    }

    /* 当前规则由 jianChaGuiZe 在 ThreadLocal 中传递，避免改动所有工具方法签名。 */
    private static final ThreadLocal<ValidationRule> CURRENT_RULE = new ThreadLocal<>();

    private static ValidationRule dangQianGuiZe() {
        ValidationRule guiZe = CURRENT_RULE.get();
        if (guiZe == null) {
            // 正常流程走不到这儿，兜个底，省得空指针
            return new ValidationRule();
        }
        return guiZe;
    }
}
