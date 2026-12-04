package com.hsxa.form.form.model;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
/**
 * FormPermissionItem —— 接口进出用的一个对象，字段就是 JSON 里那几个 key。前端照着这个取数据，名字别乱改，不然页面上一片空白。
 */
public class FormPermissionItem {

    @NotBlank(message = "授权主体类型不能为空")
    private String principalType;

    private Long principalId;

    private List<String> permissions;

    private Boolean includeChild;

    private LocalDateTime expireTime;
}
