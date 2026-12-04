package meijiequan.common;

import com.fasterxml.jackson.databind.module.SimpleModule;
import org.springframework.boot.autoconfigure.jackson.Jackson2ObjectMapperBuilderCustomizer;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.LocalDateTime;

@Configuration
public class RiQiPeiZhi {

    // 用 modulesToInstall 而不是 modules，不然会把 JavaTimeModule 顶掉
    @Bean("riQiJieXiPeiZhi")
    public Jackson2ObjectMapperBuilderCustomizer riQiPeiZhi() {
        return new Jackson2ObjectMapperBuilderCustomizer() {
            @Override
            public void customize(
                    org.springframework.http.converter.json.Jackson2ObjectMapperBuilder builder) {
                SimpleModule mo = new SimpleModule();
                mo.addDeserializer(LocalDateTime.class, new LiuRongRiQiQiJie());
                builder.modulesToInstall(mo);
            }
        };
    }
}
