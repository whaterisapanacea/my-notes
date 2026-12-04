package com.hsxa.form.api.controller;

import com.hsxa.form.common.api.ApiResponse;
import com.hsxa.form.common.util.WebUtils;
import com.hsxa.form.security.model.AuthResponse;
import com.hsxa.form.security.model.ChangePasswordRequest;
import com.hsxa.form.security.model.LoginRequest;
import com.hsxa.form.security.model.UserInfo;
import com.hsxa.form.security.service.AuthService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/v1/auth")
/**
 * AuthController —— 对外暴露的 HTTP 接口。路径那一串别随便改，改了前端全得跟着动，我上次改完忘了一处，排查了半天。
 */
public class AuthController {

    private final AuthService authService;

    public AuthController(AuthService authService) {
        this.authService = authService;
    }

    @PostMapping("/login")
    public ApiResponse<AuthResponse> login(@Valid @RequestBody LoginRequest request,
                                           HttpServletRequest servletRequest) {
        return ApiResponse.ok(authService.login(request, WebUtils.clientIp(servletRequest),
                WebUtils.userAgent(servletRequest)));
    }

    @PostMapping("/refresh")
    public ApiResponse<AuthResponse> refresh(
            @RequestHeader(value = "X-Refresh-Token", required = false) String refreshToken,
            @RequestBody(required = false) Map<String, Object> body) {
        String token = StringUtils.hasText(refreshToken)
                ? refreshToken : (body == null ? null : String.valueOf(body.get("refreshToken")));
        return ApiResponse.ok(authService.refresh(token));
    }

    @PostMapping("/logout")
    public ApiResponse<Void> logout(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestHeader(value = "X-Refresh-Token", required = false) String refreshToken) {
        authService.logout(bearer(authorization), refreshToken);
        return ApiResponse.ok();
    }

    @GetMapping("/me")
    public ApiResponse<UserInfo> me() {
        return ApiResponse.ok(authService.me());
    }

    @PutMapping("/password")
    public ApiResponse<Void> changePassword(@Valid @RequestBody ChangePasswordRequest request) {
        authService.changePassword(request);
        return ApiResponse.ok();
    }

    private String bearer(String authorization) {
        return StringUtils.hasText(authorization) && authorization.startsWith("Bearer ")
                ? authorization.substring(7) : authorization;
    }
}
