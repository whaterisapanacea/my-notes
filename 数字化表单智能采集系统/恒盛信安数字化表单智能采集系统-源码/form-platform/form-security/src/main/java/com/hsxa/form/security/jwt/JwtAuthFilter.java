package com.hsxa.form.security.jwt;

import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.security.model.CurrentUser;
import com.hsxa.form.security.service.UserPermissionService;
import io.jsonwebtoken.Claims;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.authentication.WebAuthenticationDetailsSource;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;

/**
 * Bearer Token 认证过滤器。令牌不对的时候这里不抛异常，
 * 就让请求继续往下走，最后交给 AuthenticationEntryPoint 统一返回 401。
 * 这么写是为了别把 401 的格式搞出两套，前端不好处理。
 */
@Component
public class JwtAuthFilter extends OncePerRequestFilter {

    private static final Logger log = LoggerFactory.getLogger(JwtAuthFilter.class);

    private final JwtService jwtService;
    private final UserPermissionService permissionService;

    public JwtAuthFilter(JwtService jwtService, UserPermissionService permissionService) {
        this.jwtService = jwtService;
        this.permissionService = permissionService;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
            throws ServletException, IOException {
        String header = request.getHeader("Authorization");
        // 必须是 Bearer 开头，别的格式一律当没带令牌
        if (StringUtils.hasText(header) && header.startsWith("Bearer ")) {
            // "Bearer " 正好 7 个字符，从第 7 位往后切
            String token = header.substring(7).trim();
            try {
                Claims shengMing = jwtService.parse(token);
                String leiXing = shengMing.get("type", String.class);
                boolean shiFangWenLingPai = JwtService.TYPE_ACCESS.equals(leiXing);
                boolean zaiHeiMingDan = jwtService.isBlacklisted(shengMing.getId());
                if (shiFangWenLingPai && !zaiHeiMingDan) {
                    String zhuTi = shengMing.getSubject();
                    Long userId = Long.valueOf(zhuTi);
                    CurrentUser yongHu = permissionService.load(userId);
                    if (yongHu != null) {
                        // 原来用 stream 一行写完，后来发现断点不好打，还是老实循环吧
                        Set<String> quanXianJi = yongHu.getPermissions();
                        List<SimpleGrantedAuthority> quanXianLieBiao = new ArrayList<>();
                        for (String yiGeQuanXian : quanXianJi) {
                            SimpleGrantedAuthority quanXian = new SimpleGrantedAuthority(yiGeQuanXian);
                            quanXianLieBiao.add(quanXian);
                        }
                        UsernamePasswordAuthenticationToken renZhengPingJu =
                                new UsernamePasswordAuthenticationToken(yongHu, null, quanXianLieBiao);
                        // 把请求的 IP、session 之类的细节也塞进去，后面审计可能要用
                        renZhengPingJu.setDetails(new WebAuthenticationDetailsSource().buildDetails(request));
                        SecurityContextHolder.getContext().setAuthentication(renZhengPingJu);
                    }
                }
            } catch (Exception yiChang) {
                // 令牌过期、签名不对都会走到这儿，debug 级别就够了，别刷屏
                log.debug("JWT 认证失败 uri={} reason={}", request.getRequestURI(), yiChang.getMessage());
            }
        }
        // 不管认没认证成功，都得放行，后面还有别的过滤器
        chain.doFilter(request, response);
    }
}
