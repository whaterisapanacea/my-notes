package com.hsxa.form.common.util;

import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.UUID;

/**
 * 业务编号生成器。提交凭证号、导出任务号都从这儿出。
 * 随机数用的是 SecureRandom，别手痒改成 Random，虽然快一点，但重复了要出事。
 */
public final class IdUtils {

    private static final SecureRandom RANDOM = new SecureRandom();
    private static final DateTimeFormatter DAY = DateTimeFormatter.ofPattern("yyyyMMdd");
    private static final DateTimeFormatter SECOND = DateTimeFormatter.ofPattern("yyyyMMddHHmmss");

    private IdUtils() {
        // 工具类，别 new
    }

    public static String uuid() {
        return UUID.randomUUID().toString();
    }

    /** 提交凭证号：{formCode}-{yyyyMMdd}-{6 位随机}。 */
    public static String submissionNo(String formCode) {
        // 表单编码可能为空，也可能带一堆非法字符，先兜底再清洗
        String qianZhui;
        if (formCode == null || formCode.isBlank()) {
            qianZhui = "FORM";
        } else {
            qianZhui = formCode;
        }
        // 只留字母数字和下划线，别的全干掉，最后统一转大写
        qianZhui = qianZhui.replaceAll("[^A-Za-z0-9_]", "").toUpperCase();

        String riQi = LocalDateTime.now().format(DAY);
        int suiJiShu = RANDOM.nextInt(1_000_000);
        // 补零补到 6 位，不然 123 会变成 "123"，跟别人长度对不上
        String suiJiBuQi = String.format("%06d", suiJiShu);

        String jieGuo = qianZhui + "-" + riQi + "-" + suiJiBuQi;
        return jieGuo;
    }

    /** 导出任务号：EXP-yyyyMMddHHmmss-4 位随机。 */
    public static String exportTaskNo() {
        String shiJian = LocalDateTime.now().format(SECOND);
        int suiJiShu = RANDOM.nextInt(10_000);
        String suiJiBuQi = String.format("%04d", suiJiShu);
        String jieGuo = "EXP-" + shiJian + "-" + suiJiBuQi;
        return jieGuo;
    }
}
