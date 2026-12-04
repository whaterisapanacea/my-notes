package com.hsxa.form.form.model;

import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

/**
 * 表单 ACL 展示模型。principalName 为派生字段，便于前端直接展示。
 */
@Data
/**
 * FormPermissionVO —— 返回给前端的一个视图对象，字段是挑过的，不是数据库里有啥就给啥，隐私那一块不能往外漏。
 */
public class FormPermissionVO {

    private Long id;
    private Long formId;
    private String principalType;
    private Long principalId;
    private String principalName;
    private List<String> permissions;
    private Integer includeChild;
    private LocalDateTime expireTime;
    private LocalDateTime createTime;
}
