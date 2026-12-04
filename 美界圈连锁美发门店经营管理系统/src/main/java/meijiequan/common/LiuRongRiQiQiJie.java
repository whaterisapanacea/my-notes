package meijiequan.common;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.DeserializationContext;
import com.fasterxml.jackson.databind.JsonDeserializer;

import java.io.IOException;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/**
 * 前端传过来的时间格式五花八门，T 和空格都收一下，
 * 免得页面上一不小心就 400 了。
 */
public class LiuRongRiQiQiJie extends JsonDeserializer<LocalDateTime> {

    private static final DateTimeFormatter[] ShiGe = {
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"),
            DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss"),
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm"),
            DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm")
    };

    @Override
    public LocalDateTime deserialize(JsonParser p, DeserializationContext ctxt)
            throws IOException, JsonProcessingException {
        String s = p.getText();
        if (s == null || s.trim().isEmpty()) {
            return null;
        }
        String v = s.trim();
        for (int i = 0; i < ShiGe.length; i++) {
            try {
                return LocalDateTime.parse(v, ShiGe[i]);
            } catch (Exception e) {
                // 换下一种格式试试
            }
        }
        try {
            return LocalDate.parse(v).atStartOfDay();
        } catch (Exception e) {
            throw new JsonProcessingException("时间格式看不懂：" + s) {
            };
        }
    }
}
