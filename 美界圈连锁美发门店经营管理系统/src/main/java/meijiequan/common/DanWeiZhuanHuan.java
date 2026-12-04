package meijiequan.common;

import java.util.Map;

public class DanWeiZhuanHuan {

    // 从请求体里取整数，取不到就当0
    public static int shu(Object v) {
        if (v == null) {
            return 0;
        }
        if (v instanceof Number) {
            return ((Number) v).intValue();
        }
        try {
            return Integer.parseInt(String.valueOf(v).trim());
        } catch (Exception e) {
            return 0;
        }
    }

    // 从请求体里取字符串，空的当没传
    public static String wen(Map<String, Object> dan, String key) {
        if (dan == null) {
            return null;
        }
        Object v = dan.get(key);
        if (v == null) {
            return null;
        }
        String s = String.valueOf(v).trim();
        if (s.isEmpty()) {
            return null;
        }
        return s;
    }

    // 从请求体里取整数，取不到给个默认值
    public static int shuZhi(Map<String, Object> dan, String key) {
        if (dan == null || dan.get(key) == null) {
            return 0;
        }
        return shu(dan.get(key));
    }
}
