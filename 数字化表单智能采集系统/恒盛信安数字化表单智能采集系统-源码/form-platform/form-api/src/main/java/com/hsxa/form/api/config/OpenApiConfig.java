package com.hsxa.form.api.config;

import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
/**
 * OpenApiConfig —— 配置类，启动时往容器里塞几个 Bean。具体干啥的往下看，每个方法我都标了。
 */
public class OpenApiConfig {

    @Bean
    public OpenAPI formPlatformOpenApi() {
        return new OpenAPI().info(new Info()
                .title("恒盛信安数字化表单智能采集系统 API")
                .version("1.0.0")
                .description("严格依据 docs/08 接口设计；仅开发/测试环境开放。"));
    }
}
