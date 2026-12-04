package com.hsxa.form.security.crypto;

import com.hsxa.form.security.config.CryptoProperties;
import org.springframework.stereotype.Service;

import javax.crypto.Cipher;
import javax.crypto.Mac;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Base64;

/**
 * 敏感字段加密（AES-256-GCM）和等值检索用的 HMAC。
 * 密文前面带 ENC: 前缀，这样重复加密的时候能认出来，不会套娃。
 *
 * 这个类里的算法、密钥长度、IV 长度、GCM tag 长度全都是有讲究的，
 * 谁要改先跟安全那边打招呼，别看着不顺眼就动，出了事可不是闹着玩的。
 */
@Service
public class CryptoService {

    private static final String PREFIX = "ENC:";
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final int IV_LENGTH = 12;

    private final byte[] dataKey;
    private final byte[] hmacKey;

    public CryptoService(CryptoProperties properties) {
        // dataKey 是 Base64 的，要先解开；解出来不是 32 字节就直接报错，不能凑合
        this.dataKey = jieXiMiYao(properties.getDataKey());
        // hmacKey 没配就给个空数组，后面真用到了会抛异常，总比悄悄用个默认密钥强
        if (properties.getHmacKey() == null) {
            this.hmacKey = new byte[0];
        } else {
            this.hmacKey = properties.getHmacKey().getBytes(StandardCharsets.UTF_8);
        }
    }

    public String encrypt(String plain) {
        // 空值不加密，原样返回，调用方自己保证别把空串当密文
        if (plain == null || plain.isEmpty()) {
            return plain;
        }
        try {
            byte[] chuShiXiangLiang = new byte[IV_LENGTH];
            RANDOM.nextBytes(chuShiXiangLiang);

            Cipher jiaMiQi = Cipher.getInstance("AES/GCM/NoPadding");
            SecretKeySpec miYao = new SecretKeySpec(dataKey, "AES");
            GCMParameterSpec canShu = new GCMParameterSpec(128, chuShiXiangLiang);
            jiaMiQi.init(Cipher.ENCRYPT_MODE, miYao, canShu);

            byte[] mingWenZiJie = plain.getBytes(StandardCharsets.UTF_8);
            byte[] miWenZiJie = jiaMiQi.doFinal(mingWenZiJie);

            // 把 IV 拼在密文前面，解密的时候才知道用哪个 IV
            ByteBuffer huanChongQu = ByteBuffer.allocate(chuShiXiangLiang.length + miWenZiJie.length);
            huanChongQu.put(chuShiXiangLiang);
            huanChongQu.put(miWenZiJie);

            String base64WenBen = Base64.getEncoder().encodeToString(huanChongQu.array());
            return PREFIX + base64WenBen;
        } catch (Exception yiChang) {
            // 这里别把原始明文带进异常消息，不然日志里又漏一遍
            throw new IllegalStateException("字段加密失败", yiChang);
        }
    }

    public String decrypt(String cipherText) {
        // 没有 ENC: 前缀说明压根没加密，直接还回去
        if (cipherText == null || !cipherText.startsWith(PREFIX)) {
            return cipherText;
        }
        try {
            String quDiaoQianZhui = cipherText.substring(PREFIX.length());
            byte[] yuanShiZiJie = Base64.getDecoder().decode(quDiaoQianZhui);

            ByteBuffer huanChongQu = ByteBuffer.wrap(yuanShiZiJie);
            byte[] chuShiXiangLiang = new byte[IV_LENGTH];
            huanChongQu.get(chuShiXiangLiang);

            byte[] miWenZiJie = new byte[huanChongQu.remaining()];
            huanChongQu.get(miWenZiJie);

            Cipher jieMiQi = Cipher.getInstance("AES/GCM/NoPadding");
            SecretKeySpec miYao = new SecretKeySpec(dataKey, "AES");
            GCMParameterSpec canShu = new GCMParameterSpec(128, chuShiXiangLiang);
            jieMiQi.init(Cipher.DECRYPT_MODE, miYao, canShu);

            byte[] mingWenZiJie = jieMiQi.doFinal(miWenZiJie);
            return new String(mingWenZiJie, StandardCharsets.UTF_8);
        } catch (Exception yiChang) {
            throw new IllegalStateException("字段解密失败", yiChang);
        }
    }

    public String hmac(String value) {
        if (value == null) {
            return null;
        }
        try {
            Mac hmacJiSuanQi = Mac.getInstance("HmacSHA256");
            SecretKeySpec miYao = new SecretKeySpec(hmacKey, "HmacSHA256");
            hmacJiSuanQi.init(miYao);

            // 先规范化再算，不然多个空格、多个横杠就算出两个不同的值，等值检索会查不到
            String guiFanHou = guiFanHua(value);
            byte[] ziJie = guiFanHou.getBytes(StandardCharsets.UTF_8);
            byte[] zhaiYao = hmacJiSuanQi.doFinal(ziJie);
            return zhuanChengShiLiuJinZhi(zhaiYao);
        } catch (Exception yiChang) {
            throw new IllegalStateException("HMAC 计算失败", yiChang);
        }
    }

    public String sha256(String value) {
        if (value == null) {
            return null;
        }
        try {
            MessageDigest zhaiYaoQi = MessageDigest.getInstance("SHA-256");
            byte[] ziJie = value.getBytes(StandardCharsets.UTF_8);
            byte[] zhaiYao = zhaiYaoQi.digest(ziJie);
            return zhuanChengShiLiuJinZhi(zhaiYao);
        } catch (Exception yiChang) {
            throw new IllegalStateException("SHA-256 计算失败", yiChang);
        }
    }

    private static String guiFanHua(String value) {
        // 空格、横杠、加号、括号这些用户随手敲的符号都去掉，只留有效内容
        return value.replaceAll("[\\s\\-+()]", "").trim();
    }

    private static byte[] jieXiMiYao(String value) {
        byte[] jieMaHou = Base64.getDecoder().decode(value);
        // AES-256 必须正好 32 字节，多一个少一个都不行
        if (jieMaHou.length != 32) {
            throw new IllegalStateException("DATA_ENC_KEY 必须为 Base64 编码的 32 字节密钥");
        }
        return jieMaHou;
    }

    private static String zhuanChengShiLiuJinZhi(byte[] bytes) {
        // 一个字节转两位十六进制，别用 Integer.toHexString，它不会补前导零
        StringBuilder pinJie = new StringBuilder(bytes.length * 2);
        for (byte yiGeZiJie : bytes) {
            int gaoSiWei = (yiGeZiJie >> 4) & 0xF;
            int diSiWei = yiGeZiJie & 0xF;
            pinJie.append(Character.forDigit(gaoSiWei, 16));
            pinJie.append(Character.forDigit(diSiWei, 16));
        }
        return pinJie.toString();
    }
}
