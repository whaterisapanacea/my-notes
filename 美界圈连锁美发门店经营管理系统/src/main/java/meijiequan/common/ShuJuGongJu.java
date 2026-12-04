package meijiequan.common;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.time.LocalDateTime;

public class ShuJuGongJu {

    // 金额一律留两位，round half up
    public static BigDecimal liangWei(double v) {
        BigDecimal b = new BigDecimal(String.valueOf(v));
        return b.setScale(2, RoundingMode.HALF_UP);
    }

    public static BigDecimal liangWei(Object v) {
        if (v == null) {
            return BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        }
        return new BigDecimal(String.valueOf(v)).setScale(2, RoundingMode.HALF_UP);
    }

    // 折扣这种四位小数的单独处理
    public static BigDecimal siWei(double v) {
        BigDecimal b = new BigDecimal(String.valueOf(v));
        return b.setScale(4, RoundingMode.HALF_UP);
    }

    public static int quZhen(Object v, int moRen) {
        if (v == null) {
            return moRen;
        }
        if (v instanceof Number) {
            return ((Number) v).intValue();
        }
        try {
            return Integer.parseInt(String.valueOf(v).trim());
        } catch (Exception e) {
            return moRen;
        }
    }

    public static double quShuang(Object v, double moRen) {
        if (v == null) {
            return moRen;
        }
        if (v instanceof Number) {
            return ((Number) v).doubleValue();
        }
        try {
            return Double.parseDouble(String.valueOf(v).trim());
        } catch (Exception e) {
            return moRen;
        }
    }

    // 传空就当没传，方便前端清空查询框
    public static String kongBuShiKong(String s) {
        if (s == null) {
            return null;
        }
        String t = s.trim();
        if (t.isEmpty()) {
            return null;
        }
        return t;
    }

    public static int zhanWei(int ye, int daXiao) {
        if (daXiao <= 0) {
            daXiao = 10;
        }
        if (ye <= 0) {
            ye = 1;
        }
        int yeShu = ye * daXiao;
        return yeShu > 0 ? yeShu : 0;
    }

    // SQLite 的日期是 TEXT，驱动自带的 getDate 解析不了 yyyy-MM-dd，手动解析
    public static LocalDate quLocalDate(String s) {
        if (s == null || s.trim().isEmpty()) {
            return null;
        }
        try {
            return LocalDate.parse(s.trim());
        } catch (Exception e) {
            return null;
        }
    }

    public static LocalDateTime quLocalDateTime(String s) {
        if (s == null || s.trim().isEmpty()) {
            return null;
        }
        // 库里存的是 yyyy-MM-dd HH:mm:ss，也兼容带 T 和小数秒的写法
        String t = s.trim();
        int dot = t.indexOf('.');
        if (dot > 0) {
            t = t.substring(0, dot);
        }
        if (t.indexOf('T') < 0) {
            t = t.replace(' ', 'T');
        }
        try {
            return LocalDateTime.parse(t);
        } catch (Exception e) {
            return null;
        }
    }

    // 写库前把时间排成 yyyy-MM-dd HH:mm:ss，和 data.sql 里的格式对齐
    public static String paiShiShiJian(LocalDateTime shiJian) {
        if (shiJian == null) {
            return null;
        }
        return shiJian.format(java.time.format.DateTimeFormatter
                .ofPattern("yyyy-MM-dd HH:mm:ss"));
    }
}
