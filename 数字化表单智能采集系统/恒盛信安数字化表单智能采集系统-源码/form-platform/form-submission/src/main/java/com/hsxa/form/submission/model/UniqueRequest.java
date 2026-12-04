package com.hsxa.form.submission.model;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

import java.util.Map;

@Data
/**
 * UniqueRequest —— 接口进出用的一个对象，字段就是 JSON 里那几个 key。前端照着这个取数据，名字别乱改，不然页面上一片空白。
 */
public class UniqueRequest {

    @NotBlank(message = "字段 key 不能为空")
    private String fieldKey;

    private Object value;

    private Map<String, Object> fields;
}
