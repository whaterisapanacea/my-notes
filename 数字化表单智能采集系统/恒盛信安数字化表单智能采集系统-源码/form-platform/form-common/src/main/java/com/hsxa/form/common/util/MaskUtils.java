package com.hsxa.form.common.util;

/**
 * 敏感数据脱敏工具。前端把星号显示得再漂亮也只是体验，
 * 服务端返回之前必须真的调一遍这里，不然接口一抓包全露了。
 * 这些规则都是拍脑袋定的，够用就行，别追求什么完美脱敏。
 */
public final class MaskUtils {

    private MaskUtils() {
        // 工具类，别 new
    }

    public static String maskPhone(String phone) {
        // 太短的根本不是手机号，原样还回去，硬截会越界
        if (phone == null || phone.length() < 7) {
            return phone;
        }
        String qianSanWei = phone.substring(0, 3);
        String houSiWei = phone.substring(phone.length() - 4);
        String jieGuo = qianSanWei + "****" + houSiWei;
        return jieGuo;
    }

    public static String maskIdCard(String idCard) {
        // 身份证至少得 8 位才敢处理，短的就当脏数据
        if (idCard == null || idCard.length() < 8) {
            return idCard;
        }
        String qianSiWei = idCard.substring(0, 4);
        String houSiWei = idCard.substring(idCard.length() - 4);
        String jieGuo = qianSiWei + "**********" + houSiWei;
        return jieGuo;
    }

    public static String maskEmail(String email) {
        // 没有 @ 的压根不是邮箱，别瞎遮
        if (email == null || !email.contains("@")) {
            return email;
        }
        int atWeiZhi = email.indexOf('@');
        String yongHuMing = email.substring(0, atWeiZhi);
        String yuMing = email.substring(atWeiZhi + 1);
        if (yongHuMing.length() <= 2) {
            // 名字太短，留一个星号就够了，再留首尾等于没遮
            String jieGuo = "*@" + yuMing;
            return jieGuo;
        }
        char shouZiMu = yongHuMing.charAt(0);
        char weiZiMu = yongHuMing.charAt(yongHuMing.length() - 1);
        String jieGuo = shouZiMu + "***" + weiZiMu + email.substring(atWeiZhi);
        return jieGuo;
    }

    public static String maskName(String name) {
        if (name == null || name.isEmpty()) {
            return name;
        }
        if (name.length() == 1) {
            // 单字姓名没地方留，全遮
            return "*";
        }
        // 本来想用 repeat 一行搞定，后来想想还是老实循环吧，看得明白
        StringBuilder xingHao = new StringBuilder();
        for (int i = 1; i < name.length(); i++) {
            xingHao.append('*');
        }
        String jieGuo = name.charAt(0) + xingHao.toString();
        return jieGuo;
    }

    public static String maskBankCard(String card) {
        // 银行卡只留后四位，前面固定四个星号一组，看着像那么回事
        if (card == null || card.length() < 8) {
            return card;
        }
        String houSiWei = card.substring(card.length() - 4);
        String jieGuo = "**** **** **** " + houSiWei;
        return jieGuo;
    }

    public static String maskAddress(String address) {
        // 地址留前 6 个字，门牌号那种细节就别露了
        if (address == null || address.length() <= 6) {
            return "******";
        }
        String qianLiuGe = address.substring(0, 6);
        String jieGuo = qianLiuGe + "******";
        return jieGuo;
    }
}
