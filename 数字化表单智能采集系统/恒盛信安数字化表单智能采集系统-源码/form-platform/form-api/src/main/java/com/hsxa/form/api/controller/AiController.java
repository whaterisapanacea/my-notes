package com.hsxa.form.api.controller;

import com.hsxa.form.ai.service.AiService;
import com.hsxa.form.common.api.ApiResponse;
import com.hsxa.form.security.annotation.RequirePermission;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1")
/**
 * AiController —— 对外暴露的 HTTP 接口。路径那一串别随便改，改了前端全得跟着动，我上次改完忘了一处，排查了半天。
 */
public class AiController {

    private final AiService aiService;
    private final String internalToken;

    public AiService getAiService() {
        return aiService;
    }

    public AiController(AiService aiService,
                        @Value("${app.ai.internal-token:dev-internal-token-change-me}") String internalToken) {
        this.aiService = aiService;
        this.internalToken = internalToken;
    }

    @PostMapping("/internal/ai/check")
    public ApiResponse<Map<String, Object>> check(
            @RequestHeader(value = "X-Internal-Token", required = false) String token,
            @RequestBody Map<String, Object> body) {
        if (!StringUtils.hasText(token) || !token.equals(internalToken)) {
            throw new com.hsxa.form.common.exception.BizException(
                    com.hsxa.form.common.api.ErrorCode.FORBIDDEN);
        }
        Object submissionId = body.get("submissionId");
        if (!(submissionId instanceof Number number)) {
            throw new com.hsxa.form.common.exception.BizException(
                    com.hsxa.form.common.api.ErrorCode.PARAM_ERROR, "submissionId 无效");
        }
        return ApiResponse.ok(aiService.check(number.longValue()));
    }

    @GetMapping("/forms/{id}/ai/results")
    @RequirePermission("form:ai:review")
    public ApiResponse<?> results(@PathVariable Long id,
                                  @RequestParam(defaultValue = "1") int page,
                                  @RequestParam(defaultValue = "20") int size,
                                  @RequestParam(required = false) String level,
                                  @RequestParam(required = false) String reviewStatus) {
        return ApiResponse.ok(aiService.results(id, page, size, level, reviewStatus));
    }

    @GetMapping("/forms/{id}/ai/results/{checkId}")
    @RequirePermission("form:ai:review")
    public ApiResponse<Map<String, Object>> detail(@PathVariable Long id, @PathVariable Long checkId) {
        return ApiResponse.ok(aiService.detail(id, checkId));
    }

    @PostMapping("/forms/{id}/ai/results/{checkId}/review")
    @RequirePermission("form:ai:review")
    public ApiResponse<Map<String, Object>> review(@PathVariable Long id, @PathVariable Long checkId,
                                                   @RequestBody Map<String, Object> body) {
        return ApiResponse.ok(aiService.review(id, checkId,
                String.valueOf(body.get("result")), String.valueOf(body.get("remark"))));
    }

    @PostMapping("/forms/{id}/ai/results/{checkId}/retry")
    @RequirePermission("form:ai:config")
    public ApiResponse<Map<String, Object>> retry(@PathVariable Long id, @PathVariable Long checkId) {
        return ApiResponse.ok(aiService.retry(id, checkId));
    }

    @GetMapping("/forms/{id}/ai/config")
    @RequirePermission("form:ai:config")
    public ApiResponse<Map<String, Object>> config(@PathVariable Long id) {
        return ApiResponse.ok(aiService.config(id));
    }

    @PutMapping("/forms/{id}/ai/config")
    @RequirePermission("form:ai:config")
    public ApiResponse<Map<String, Object>> updateConfig(@PathVariable Long id,
                                                         @RequestBody Map<String, Object> config) {
        return ApiResponse.ok(aiService.updateConfig(id, config));
    }

    @PostMapping("/forms/{id}/ai/config/test")
    @RequirePermission("form:ai:config")
    public ApiResponse<Map<String, Object>> test(@PathVariable Long id) {
        return ApiResponse.ok(aiService.health());
    }

    @GetMapping("/ai/models")
    @RequirePermission("form:ai:config")
    public ApiResponse<List<Map<String, Object>>> models() {
        return ApiResponse.ok(aiService.models());
    }

    @GetMapping("/ai/health")
    public ApiResponse<Map<String, Object>> health() {
        return ApiResponse.ok(aiService.health());
    }
}
