package com.hsxa.form.common.util;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;

import java.util.Collections;
import java.util.List;
import java.util.Map;

/**
 * JSON 工具。整个项目就用这一个 ObjectMapper 实例，别自己 new，
 * 不然配置一漂移，有的地方日期是时间戳，有的地方是字符串，前端又要来问。
 */
public final class JsonUtils {

    public static final ObjectMapper MAPPER = new ObjectMapper()
            .registerModule(new JavaTimeModule())
            .disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS)
            .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
            .setSerializationInclusion(JsonInclude.Include.NON_NULL);

    private JsonUtils() {
        // 工具类不让 new
    }

    public static String toJson(Object value) {
        // null 直接返回 null，序列化成 "null" 字符串反而容易出幺蛾子
        if (value == null) {
            return null;
        }
        try {
            String jieGuo = MAPPER.writeValueAsString(value);
            return jieGuo;
        } catch (JsonProcessingException yiChang) {
            // 这里包一层 IllegalArgumentException，上层好统一处理
            throw new IllegalArgumentException("JSON 序列化失败", yiChang);
        }
    }

    public static <T> T fromJson(String json, Class<T> type) {
        // 空串和 null 都当成没有，别让 Jackson 去解析个寂寞
        if (json == null || json.isBlank()) {
            return null;
        }
        try {
            T jieGuo = MAPPER.readValue(json, type);
            return jieGuo;
        } catch (JsonProcessingException yiChang) {
            throw new IllegalArgumentException("JSON 解析失败", yiChang);
        }
    }

    public static <T> T fromJson(String json, TypeReference<T> type) {
        // 泛型反序列化走这个重载，TypeReference 那套花活我也没完全搞明白，照抄就完事了
        if (json == null || json.isBlank()) {
            return null;
        }
        try {
            T jieGuo = MAPPER.readValue(json, type);
            return jieGuo;
        } catch (JsonProcessingException yiChang) {
            throw new IllegalArgumentException("JSON 解析失败", yiChang);
        }
    }

    public static JsonNode readTree(String json) {
        // 解析失败或者空串，给个空对象节点，调用方就不用判空了
        if (json == null || json.isBlank()) {
            return MAPPER.createObjectNode();
        }
        try {
            JsonNode jieDian = MAPPER.readTree(json);
            return jieDian;
        } catch (JsonProcessingException yiChang) {
            throw new IllegalArgumentException("JSON 解析失败", yiChang);
        }
    }

    public static Map<String, Object> toMap(String json) {
        Map<String, Object> jieGuo = fromJson(json, new TypeReference<>() {
        });
        // 解析出来是 null 就返回空 Map，别把 null 丢给调用方
        if (jieGuo == null) {
            return Collections.emptyMap();
        }
        return jieGuo;
    }

    public static List<Map<String, Object>> toList(String json) {
        List<Map<String, Object>> jieGuo = fromJson(json, new TypeReference<>() {
        });
        if (jieGuo == null) {
            return Collections.emptyList();
        }
        return jieGuo;
    }
}
