package com.hsxa.form.form.model;

import jakarta.validation.Valid;
import lombok.Data;

import java.util.ArrayList;
import java.util.List;

@Data
/**
 * FormPermissionSaveRequest —— 返回给前端的一个视图对象，字段是挑过的，不是数据库里有啥就给啥，隐私那一块不能往外漏。
 */
public class FormPermissionSaveRequest {

    @Valid
    private List<FormPermissionItem> items = new ArrayList<>();
}
