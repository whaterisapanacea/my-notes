package com.hsxa.form.validation;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;

/**
 * 条件求值和通用比较。支持 {logic,conditions} 这种组合写法，也支持
 * {field,operator,value} 这种单条件写法。
 *
 * 一开始我只写了单条件，后来产品说要"满足 A 且 B 或者 C"，没办法又加了个
 * conditions 的递归。代码不长，但递归那块第一次看容易绕，慢慢跟一遍就好了。
 */
public final class ConditionEvaluator {

    private ConditionEvaluator() {
        // 纯工具类，别 new
    }

    public static boolean matches(Object condition, Map<String, Object> values) {
        // 没条件就默认成立，这个跟表单那边的约定一致
        if (condition == null) {
            return true;
        }

        // 直接传数组的情况：里面的条件必须全部满足
        if (condition instanceof List) {
            List<?> tiaoJianLieBiao = (List<?>) condition;
            for (Object yiGeTiaoJian : tiaoJianLieBiao) {
                if (!matches(yiGeTiaoJian, values)) {
                    return false;
                }
            }
            return true;
        }

        // 不是 Map 的乱七八糟结构，咱也看不懂，就当没条件
        if (!(condition instanceof Map)) {
            return true;
        }
        Map<?, ?> tiaoJianMap = (Map<?, ?>) condition;

        Object qianTaoTiaoJian = tiaoJianMap.get("conditions");
        if (qianTaoTiaoJian != null) {
            Object luoJiZhi = tiaoJianMap.get("logic");
            String luoJi;
            if (luoJiZhi == null) {
                luoJi = "AND";
            } else {
                luoJi = String.valueOf(luoJiZhi).toUpperCase();
            }

            List<?> ziTiaoJianLieBiao;
            if (qianTaoTiaoJian instanceof List) {
                ziTiaoJianLieBiao = (List<?>) qianTaoTiaoJian;
            } else {
                // 只传了一个条件对象的情况，也给它包成 List，省得下面分两种写
                ziTiaoJianLieBiao = List.of(qianTaoTiaoJian);
            }

            if ("OR".equals(luoJi)) {
                for (Object yiGeTiaoJian : ziTiaoJianLieBiao) {
                    if (matches(yiGeTiaoJian, values)) {
                        return true;
                    }
                }
                // 空列表的时候 OR 返回 true，这个行为有点反直觉，但前端也是这么算的
                return ziTiaoJianLieBiao.isEmpty();
            }

            // 不是 OR 就按 AND 处理，注意 AND 的空列表是 true
            for (Object yiGeTiaoJian : ziTiaoJianLieBiao) {
                if (!matches(yiGeTiaoJian, values)) {
                    return false;
                }
            }
            return true;
        }

        Object ziDuan = tiaoJianMap.get("field");
        if (ziDuan == null) {
            return true;
        }

        Object shiJiZhi = values.get(String.valueOf(ziDuan));
        Object caoZuoFuZhi = tiaoJianMap.get("operator");

        String caoZuoFu;
        if (caoZuoFuZhi == null) {
            caoZuoFu = "eq";
        } else {
            caoZuoFu = String.valueOf(caoZuoFuZhi);
        }

        return compare(shiJiZhi, caoZuoFu, tiaoJianMap.get("value"));
    }

    public static boolean compare(Object actual, String operator, Object expected) {
        String caoZuoFu;
        if (operator == null) {
            caoZuoFu = "eq";
        } else {
            // 这里用默认 locale 的 toLowerCase，跟原来保持一致，别手贱改成 Locale.ROOT
            caoZuoFu = operator.toLowerCase();
        }

        // 操作符就下面这些，写成一长串 if 虽然丑，但加新操作符的时候好找
        if ("eq".equals(caoZuoFu)) {
            return zhiShiFouXiangDeng(actual, expected);
        }
        if ("ne".equals(caoZuoFu)) {
            return !zhiShiFouXiangDeng(actual, expected);
        }
        if ("gt".equals(caoZuoFu) || "gte".equals(caoZuoFu) || "ge".equals(caoZuoFu)) {
            return biJiaoDaXiao(actual, expected, caoZuoFu);
        }
        if ("lt".equals(caoZuoFu) || "lte".equals(caoZuoFu) || "le".equals(caoZuoFu)) {
            return biJiaoDaXiao(actual, expected, caoZuoFu);
        }
        if ("in".equals(caoZuoFu)) {
            return baoHanZhi(expected, actual);
        }
        if ("notIn".equals(caoZuoFu) || "notin".equals(caoZuoFu)) {
            return !baoHanZhi(expected, actual);
        }
        if ("contains".equals(caoZuoFu)) {
            return baoHanZhi(actual, expected);
        }
        if ("notContains".equals(caoZuoFu) || "notcontains".equals(caoZuoFu)) {
            return !baoHanZhi(actual, expected);
        }
        if ("empty".equals(caoZuoFu)) {
            return isEmpty(actual);
        }
        if ("notEmpty".equals(caoZuoFu) || "notempty".equals(caoZuoFu)) {
            return !isEmpty(actual);
        }
        if ("between".equals(caoZuoFu)) {
            return zaiQuJianNei(actual, expected);
        }

        // 不认识的操作符返回 false，别默默放过，不然规则写错了都发现不了
        return false;
    }

    private static boolean biJiaoDaXiao(Object shiJiZhi, Object qiWangZhi, String caoZuoFu) {
        int biJiaoJieGuo = biJiaoShunXu(shiJiZhi, qiWangZhi);

        // Integer.MIN_VALUE 是"没法比"的标记，不是真的最小值
        if (biJiaoJieGuo == Integer.MIN_VALUE) {
            return false;
        }

        if ("gt".equals(caoZuoFu)) {
            return biJiaoJieGuo > 0;
        }
        if ("gte".equals(caoZuoFu) || "ge".equals(caoZuoFu)) {
            return biJiaoJieGuo >= 0;
        }
        if ("lt".equals(caoZuoFu)) {
            return biJiaoJieGuo < 0;
        }
        if ("lte".equals(caoZuoFu) || "le".equals(caoZuoFu)) {
            return biJiaoJieGuo <= 0;
        }
        return false;
    }

    public static boolean isEmpty(Object value) {
        if (value == null) {
            return true;
        }

        // 字符串全是空格也算空，这个坑我踩过，用户填了个空格提交上来，required 没拦住
        if (value instanceof CharSequence) {
            CharSequence wenBen = (CharSequence) value;
            return wenBen.toString().isBlank();
        }
        if (value instanceof Collection) {
            Collection<?> jiHe = (Collection<?>) value;
            return jiHe.isEmpty();
        }
        if (value instanceof Map) {
            Map<?, ?> map = (Map<?, ?>) value;
            return map.isEmpty();
        }
        if (value.getClass().isArray()) {
            Object[] shuZu = (Object[]) value;
            return shuZu.length == 0;
        }

        // 数字 0、false 这些都不算空，别自己加戏
        return false;
    }

    private static boolean zhiShiFouXiangDeng(Object zhiA, Object zhiB) {
        if (zhiA == null || zhiB == null) {
            // 两边都 null 才算相等，这个跟 Objects.equals 一个意思
            return zhiA == zhiB;
        }

        BigDecimal shuA = zhuanShuZhi(zhiA);
        BigDecimal shuB = zhuanShuZhi(zhiB);
        if (shuA != null && shuB != null) {
            // 数字按值比，1 和 1.0 得算相等，不能直接 String.equals
            return shuA.compareTo(shuB) == 0;
        }

        if (zhiA instanceof Boolean || zhiB instanceof Boolean) {
            // 布尔值忽略大小写，"true" 和 "TRUE" 都认
            return String.valueOf(zhiA).equalsIgnoreCase(String.valueOf(zhiB));
        }

        return String.valueOf(zhiA).equals(String.valueOf(zhiB));
    }

    private static int biJiaoShunXu(Object zhiA, Object zhiB) {
        if (zhiA == null || zhiB == null) {
            return Integer.MIN_VALUE;
        }

        BigDecimal shuA = zhuanShuZhi(zhiA);
        BigDecimal shuB = zhuanShuZhi(zhiB);
        if (shuA != null && shuB != null) {
            return shuA.compareTo(shuB);
        }

        try {
            // 日期、字符串这些都实现了 Comparable，直接强转比就行
            @SuppressWarnings({"unchecked", "rawtypes"})
            int biJiaoJieGuo = ((Comparable) zhiA).compareTo(zhiB);
            return biJiaoJieGuo;
        } catch (ClassCastException ex) {
            // 类型不一样没法比，比如 String 和 Integer，返回哨兵值
            return Integer.MIN_VALUE;
        }
    }

    private static boolean zaiQuJianNei(Object shiJiZhi, Object qiWangZhi) {
        List<Object> jieXianLieBiao = zhuanLieBiao(qiWangZhi);
        if (jieXianLieBiao.size() < 2) {
            return false;
        }

        int xiaJieBiJiao = biJiaoShunXu(shiJiZhi, jieXianLieBiao.get(0));
        int shangJieBiJiao = biJiaoShunXu(shiJiZhi, jieXianLieBiao.get(1));

        // 闭区间，两头都算在内
        return xiaJieBiJiao != Integer.MIN_VALUE
                && shangJieBiJiao != Integer.MIN_VALUE
                && xiaJieBiJiao >= 0
                && shangJieBiJiao <= 0;
    }

    private static boolean baoHanZhi(Object rongQi, Object muBiaoZhi) {
        if (rongQi == null) {
            return false;
        }

        if (rongQi instanceof Collection) {
            Collection<?> jiHe = (Collection<?>) rongQi;
            for (Object yiGeYuanSu : jiHe) {
                if (zhiShiFouXiangDeng(yiGeYuanSu, muBiaoZhi)) {
                    return true;
                }
            }
            return false;
        }

        if (rongQi.getClass().isArray()) {
            Object[] shuZu = (Object[]) rongQi;
            for (Object yiGeYuanSu : shuZu) {
                if (zhiShiFouXiangDeng(yiGeYuanSu, muBiaoZhi)) {
                    return true;
                }
            }
            return false;
        }

        // 剩下的当字符串处理，做子串判断
        return String.valueOf(rongQi).contains(String.valueOf(muBiaoZhi));
    }

    private static List<Object> zhuanLieBiao(Object zhi) {
        List<Object> jieGuo = new ArrayList<>();

        if (zhi instanceof Collection) {
            Collection<?> jiHe = (Collection<?>) zhi;
            jieGuo.addAll(jiHe);
        } else if (zhi != null && zhi.getClass().isArray()) {
            Object[] shuZu = (Object[]) zhi;
            for (Object yiGeYuanSu : shuZu) {
                jieGuo.add(yiGeYuanSu);
            }
        } else if (zhi != null) {
            // 单个值也包成 List，这样 between 那边就不用判断两种类型了
            jieGuo.add(zhi);
        }

        return jieGuo;
    }

    private static BigDecimal zhuanShuZhi(Object zhi) {
        if (zhi instanceof BigDecimal) {
            return (BigDecimal) zhi;
        }

        if (zhi instanceof Number) {
            Number shuZi = (Number) zhi;
            try {
                return new BigDecimal(shuZi.toString());
            } catch (NumberFormatException ex) {
                return null;
            }
        }

        if (zhi instanceof CharSequence) {
            CharSequence wenBen = (CharSequence) zhi;
            // 只认普通数字，前后空格前面调用方已经 trim 过了，这里不重复弄
            if (wenBen.toString().matches("-?\\d+(\\.\\d+)?")) {
                try {
                    return new BigDecimal(wenBen.toString());
                } catch (NumberFormatException ex) {
                    return null;
                }
            }
        }

        return null;
    }
}
