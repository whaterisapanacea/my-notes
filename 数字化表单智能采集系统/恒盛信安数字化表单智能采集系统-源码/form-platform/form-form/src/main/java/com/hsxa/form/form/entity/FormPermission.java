package com.hsxa.form.form.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("form_permission")
/**
 * FormPermission —— 这个类没啥逻辑，就是个数据容器。我一开始想给字段起个好听点的名字，试了一下发现全是坑，老老实实跟数据库保持一致最省事。
 */
public class FormPermission {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long formId;
    private String principalType;
    private Long principalId;
    private String permissions;
    private Integer includeChild;
    private LocalDateTime expireTime;
    private Long createBy;
    private LocalDateTime createTime;
}
