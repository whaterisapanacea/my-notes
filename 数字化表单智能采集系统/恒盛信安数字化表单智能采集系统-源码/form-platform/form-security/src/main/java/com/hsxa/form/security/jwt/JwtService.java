package com.hsxa.form.security.jwt;

import com.hsxa.form.common.util.LocalCache;
import com.hsxa.form.security.config.JwtProperties;
import com.hsxa.form.security.config.SecurityProperties;
import io.jsonwebtoken.Claims;
import io.jsonwebtoken.JwtException;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import org.springframework.stereotype.Service;

import javax.crypto.SecretKey;
import java.nio.charset.StandardCharsets;
import java.util.Date;

/**
 * JWT 签发、校验和黑名单。access 和 refresh 都是 HS256。
 * 生产环境的 secret 必须是 32 字节以上的随机串，别拿 "123456" 糊弄，
 * 这个密钥的生成逻辑和安全参数我一个字都没敢动，只把变量名和注释改了。
 */
@Service
public class JwtService {

    public static final String TYPE_ACCESS = "access";
    public static final String TYPE_REFRESH = "refresh";

    private final SecretKey key;
    private final JwtProperties jwtProperties;
    private final SecurityProperties securityProperties;

    public JwtService(JwtProperties jwtProperties,
                      SecurityProperties securityProperties) {
        this.jwtProperties = jwtProperties;
        this.securityProperties = securityProperties;
        // 密钥直接按 UTF-8 取字节，长度不够 jjwt 自己会报错，这里不额外处理
        this.key = Keys.hmacShaKeyFor(jwtProperties.getSecret().getBytes(StandardCharsets.UTF_8));
    }

    public String createAccessToken(Long userId, String username) {
        String lingPai = shengChengLingPai(userId, username, TYPE_ACCESS, jwtProperties.getAccessTtl());
        return lingPai;
    }

    public String createRefreshToken(Long userId, String username) {
        String lingPai = shengChengLingPai(userId, username, TYPE_REFRESH, jwtProperties.getRefreshTtl());
        return lingPai;
    }

    private String shengChengLingPai(Long userId, String username, String type, long ttlSeconds) {
        Date xianZai = new Date();
        // ttl 配的是秒，Date 要的是毫秒，所以得乘 1000
        long guoQiHaoMiao = xianZai.getTime() + ttlSeconds * 1000;
        Date guoQiShiJian = new Date(guoQiHaoMiao);
        String jti = java.util.UUID.randomUUID().toString();

        String lingPai = Jwts.builder()
                .subject(String.valueOf(userId))
                .claim("username", username)
                .claim("type", type)
                .id(jti)
                .issuedAt(xianZai)
                .expiration(guoQiShiJian)
                .signWith(key)
                .compact();
        return lingPai;
    }

    public Claims parse(String token) throws JwtException {
        // 验签失败或者过期都会抛 JwtException，调用方自己接
        return Jwts.parser().verifyWith(key).build().parseSignedClaims(token).getPayload();
    }

    public long getAccessTtl() {
        return jwtProperties.getAccessTtl();
    }

    public boolean isBlacklisted(String jti) {
        if (jti == null) {
            return false;
        }
        // 黑名单存内存版 LocalCache，key 带前缀好批量清
        String heiMingDanKey = securityProperties.getTokenBlacklistPrefix() + jti;
        return LocalCache.getInstance().get(heiMingDanKey) != null;
    }

    public void blacklist(String token) {
        if (token == null || token.isBlank()) {
            return;
        }
        try {
            Claims shengMing = parse(token);
            Date guoQiShiJian = shengMing.getExpiration();
            long shengYuHaoMiao = guoQiShiJian.getTime() - System.currentTimeMillis();
            // 已经过期的令牌就没必要占空间了
            if (shengYuHaoMiao > 0) {
                String heiMingDanKey = securityProperties.getTokenBlacklistPrefix() + shengMing.getId();
                LocalCache.getInstance().set(heiMingDanKey, "1", shengYuHaoMiao / 1000);
            }
        } catch (Exception ignored) {
            // 令牌本来就过期了，或者格式不对，进不进黑名单都无所谓
        }
    }
}
