package com.hsxa.form.security.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.hsxa.form.common.api.ApiResponse;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.util.JsonUtils;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.MediaType;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.security.web.access.AccessDeniedHandler;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * 安全过滤器链里的 401/403 统一响应。
 * 要是不处理，Spring Security 默认会返回一个 HTML 登录页，前端拿到一堆标签直接懵，
 * 所以我们自己写 JSON 回去，字段跟业务接口保持一致。
 */
public class RestSecurityHandlers {

    private static final ObjectMapper MAPPER = JsonUtils.MAPPER;

    public static class EntryPoint implements AuthenticationEntryPoint {
        @Override
        public void commence(HttpServletRequest request, HttpServletResponse response,
                             AuthenticationException authException) throws IOException {
            // 没登录或者令牌过期，统一 401
            write(response, HttpServletResponse.SC_UNAUTHORIZED,
                    ApiResponse.error(ErrorCode.UNAUTHORIZED.getCode(), ErrorCode.UNAUTHORIZED.getMessage()));
        }
    }

    public static class DeniedHandler implements AccessDeniedHandler {
        @Override
        public void handle(HttpServletRequest request, HttpServletResponse response,
                           AccessDeniedException accessDeniedException) throws IOException {
            // 登录了但权限不够，统一 403
            write(response, HttpServletResponse.SC_FORBIDDEN,
                    ApiResponse.error(ErrorCode.FORBIDDEN.getCode(), ErrorCode.FORBIDDEN.getMessage()));
        }
    }

    private static void write(HttpServletResponse response, int status, ApiResponse<?> fanHuiTi) throws IOException {
        response.setStatus(status);
        // 编码一定要设，不然中文错误提示会变成问号
        response.setCharacterEncoding(StandardCharsets.UTF_8.name());
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);
        String wenBen = MAPPER.writeValueAsString(fanHuiTi);
        response.getWriter().write(wenBen);
    }
}
