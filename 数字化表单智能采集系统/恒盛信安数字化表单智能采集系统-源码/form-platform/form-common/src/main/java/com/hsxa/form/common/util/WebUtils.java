package com.hsxa.form.common.util;

import jakarta.servlet.http.HttpServletRequest;
import org.springframework.util.StringUtils;

/**
 * 跟 HTTP 请求相关的一点小工具，目前就取 IP 和 User-Agent 这俩。
 * 取 IP 这块坑挺多的，前面挂了 Nginx 之后 getRemoteAddr 拿到的是代理地址，
 * 所以得先看 X-Forwarded-For，再看 X-Real-IP，最后才兜底。
 */
public final class WebUtils {

    private WebUtils() {
        // 工具类，别 new
    }

    public static String clientIp(HttpServletRequest request) {
        if (request == null) {
            return null;
        }
        String xff = request.getHeader("X-Forwarded-For");
        if (StringUtils.hasText(xff)) {
            // 这个头可能是 "客户端,代理1,代理2" 一串，取第一个才是真实客户端
            String[] ipShuZu = xff.split(",");
            String diYiGe = ipShuZu[0];
            return diYiGe.trim();
        }
        String zhenShiIp = request.getHeader("X-Real-IP");
        if (StringUtils.hasText(zhenShiIp)) {
            return zhenShiIp.trim();
        }
        // 前面两个都没有，那就只能信容器给的了
        return request.getRemoteAddr();
    }

    public static String userAgent(HttpServletRequest request) {
        if (request == null) {
            return null;
        }
        String ua = request.getHeader("User-Agent");
        if (ua == null) {
            return null;
        }
        // UA 有时候能长到离谱，数据库字段放不下，先砍到 500
        if (ua.length() > 500) {
            String jieQu = ua.substring(0, 500);
            return jieQu;
        }
        return ua;
    }
}
