package com.hsxa.form.form.model;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/**
 * FormCreateRequest —— 接口进出用的一个对象，字段就是 JSON 里那几个 key。前端照着这个取数据，名字别乱改，不然页面上一片空白。
 */
public class FormCreateRequest {

    @NotBlank(message = "请输入表单名称")
    @Size(max = 128, message = "表单名称不能超过 128 个字符")
    private String name;

    @Size(max = 32, message = "表单编码不能超过 32 个字符")
    private String code;

    @Size(max = 512, message = "表单描述不能超过 512 个字符")
    private String description;

    private Long categoryId;

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getCode() {
        return code;
    }

    public void setCode(String code) {
        this.code = code;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public Long getCategoryId() {
        return categoryId;
    }

    public void setCategoryId(Long categoryId) {
        this.categoryId = categoryId;
    }
}
