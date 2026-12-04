package com.hsxa.form.security.config;

import com.hsxa.form.security.jwt.JwtAuthFilter;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;

import java.util.Arrays;
import java.util.List;

/**
 * 安全总配置。这里只动结构不动规则，白名单路径、认证方式都是跟文档对过的，
 * 尤其是下面那一串 permitAll 的路径，加之前先想清楚，别手一抖把管理接口放出去了。
 */
@Configuration
@EnableWebSecurity
@EnableMethodSecurity
@EnableConfigurationProperties({JwtProperties.class, SecurityProperties.class, CryptoProperties.class})
public class SecurityConfig {

    private final JwtAuthFilter jwtAuthFilter;

    @Value("${app.cors.allowed-origins:}")
    private String allowedOrigins;

    public SecurityConfig(JwtAuthFilter jwtAuthFilter) {
        this.jwtAuthFilter = jwtAuthFilter;
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        // 强度 10 是商量过的，再高登录会明显变慢，再低又不安全
        return new BCryptPasswordEncoder(10);
    }

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        // 这一串是 Spring Security 的链式写法，看着有点长，其实一步一句
        http
                // 前后端分离，用不上 CSRF，直接关
                .csrf(csrf -> csrf.disable())
                // 跨域交给下面的 corsConfigurationSource 处理
                .cors(cors -> cors.configurationSource(corsConfigurationSource()))
                // 不存 session，全靠 JWT
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth
                        // 浏览器的预检请求得放行，不然跨域直接挂
                        .requestMatchers(HttpMethod.OPTIONS, "/**").permitAll()
                        .requestMatchers(
                                "/api/v1/auth/login",
                                "/api/v1/auth/refresh",
                                "/",
                                "/index.html",
                                "/favicon.ico",
                                "/assets/**",
                                "/login",
                                "/forms",
                                "/forms/**",
                                "/fill/**",
                                "/s/**",
                                "/api/v1/public/**",
                                "/api/v1/internal/**",
                                "/actuator/health",
                                "/actuator/info",
                                "/v3/api-docs/**",
                                "/swagger-ui/**",
                                "/swagger-ui.html",
                                "/error"
                        ).permitAll()
                        // 剩下的全部要登录，别漏了
                        .anyRequest().authenticated())
                .exceptionHandling(ex -> ex
                        .authenticationEntryPoint(new RestSecurityHandlers.EntryPoint())
                        .accessDeniedHandler(new RestSecurityHandlers.DeniedHandler()))
                // JWT 过滤器要排在用户名密码过滤器前面，顺序错了拿不到用户
                .addFilterBefore(jwtAuthFilter, UsernamePasswordAuthenticationFilter.class);
        return http.build();
    }

    @Bean
    public CorsConfigurationSource corsConfigurationSource() {
        CorsConfiguration kuaYuPeiZhi = new CorsConfiguration();
        // 允许的来源从配置里读，没配就保持空，别图省事写个 *
        if (allowedOrigins != null && !allowedOrigins.isBlank()) {
            String[] laiYuanShuZu = allowedOrigins.split(",");
            List<String> laiYuanLieBiao = Arrays.asList(laiYuanShuZu);
            kuaYuPeiZhi.setAllowedOrigins(laiYuanLieBiao);
        }
        kuaYuPeiZhi.setAllowedMethods(List.of("GET", "POST", "PUT", "DELETE", "OPTIONS"));
        kuaYuPeiZhi.setAllowedHeaders(List.of("*"));
        // 这个头要暴露给前端，不然前端读不到 traceId
        kuaYuPeiZhi.setExposedHeaders(List.of("X-Trace-Id"));
        kuaYuPeiZhi.setAllowCredentials(true);
        kuaYuPeiZhi.setMaxAge(3600L);

        UrlBasedCorsConfigurationSource peiZhiYuan = new UrlBasedCorsConfigurationSource();
        peiZhiYuan.registerCorsConfiguration("/**", kuaYuPeiZhi);
        return peiZhiYuan;
    }
}
