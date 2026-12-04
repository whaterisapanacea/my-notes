package com.hsxa.form.common.trace;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.UUID;
import java.util.regex.Pattern;

/**
 * 给每个请求生成或者透传一个 traceId，塞进 MDC，再写到响应头 X-Trace-Id 上。
 * 外面传进来的值不能直接用，鬼知道会传什么奇怪字符进来，所以只认 8~64 位的安全字符，
 * 这是防止有人往日志里注入乱七八糟的东西，安全那边特意提过。
 */
@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
public class TraceIdFilter extends OncePerRequestFilter {

    private static final Pattern SAFE = Pattern.compile("^[A-Za-z0-9_-]{8,64}$");

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
            throws ServletException, IOException {
        String chuanRuDe = request.getHeader(TraceContext.HEADER);
        String guiJiId;
        // 先判断有没有传、格式对不对，两个条件都满足才敢用外面的
        boolean nengYong = StringUtils.hasText(chuanRuDe) && SAFE.matcher(chuanRuDe).matches();
        if (nengYong) {
            guiJiId = chuanRuDe;
        } else {
            // 没传或者格式不对，就自己造一个，去掉横杠再截 16 位，短一点好看
            String suiJi = UUID.randomUUID().toString();
            String quHengGang = suiJi.replace("-", "");
            guiJiId = quHengGang.substring(0, 16);
        }
        TraceContext.setTraceId(guiJiId);
        response.setHeader(TraceContext.HEADER, guiJiId);
        try {
            chain.doFilter(request, response);
        } finally {
            // 这里必须 finally，业务抛异常也得把 MDC 清干净
            TraceContext.clear();
        }
    }
}
