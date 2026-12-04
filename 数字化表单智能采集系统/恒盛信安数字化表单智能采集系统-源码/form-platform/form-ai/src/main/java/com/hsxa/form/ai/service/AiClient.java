package com.hsxa.form.ai.service;

import com.hsxa.form.common.util.JsonUtils;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.time.Duration;
import java.util.Map;

/** 调用 Python AI 服务，所有异常由调用方降级处理，不影响提交链路。 */
@Service
/**
 * AiClient —— 服务层，Controller 调的就是它。别在里面写太绕的东西，后面维护的人会骂街的。
 */
public class AiClient {

    private final RestClient client;
    private final String internalToken;

    public AiClient(@Value("${app.ai.service-url:http://127.0.0.1:8000}") String serviceUrl,
                    @Value("${app.ai.internal-token:dev-internal-token-change-me}") String internalToken,
                    @Value("${app.ai.timeout-seconds:3}") int timeoutSeconds) {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofSeconds(timeoutSeconds));
        factory.setReadTimeout(Duration.ofSeconds(Math.max(timeoutSeconds, 10)));
        this.client = RestClient.builder()
                .baseUrl(serviceUrl)
                .requestFactory(factory)
                .build();
        this.internalToken = internalToken;
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> check(Map<String, Object> payload) {
        return client.post()
                .uri("/internal/ai/check")
                .header("X-Internal-Token", internalToken)
                .contentType(MediaType.APPLICATION_JSON)
                .body(JsonUtils.toJson(payload))
                .retrieve()
                .body(Map.class);
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> health() {
        return client.get()
                .uri("/ai/health")
                .retrieve()
                .body(Map.class);
    }
}
