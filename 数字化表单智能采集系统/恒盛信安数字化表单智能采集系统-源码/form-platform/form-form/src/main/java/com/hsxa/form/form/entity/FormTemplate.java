package com.hsxa.form.form.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("form_template")
/**
 * FormTemplate —— 这个类没啥逻辑，就是个数据容器。我一开始想给字段起个好听点的名字，试了一下发现全是坑，老老实实跟数据库保持一致最省事。
 */
public class FormTemplate {

    @TableId(type = IdType.AUTO)
    private Long id;
    private String code;
    private String name;
    private String description;
    private Long categoryId;
    private String status;
    private Long currentVersionId;
    private String accessMode;
    private String accessPasswordHash;
    private Integer submitLimit;
    private String limitPeriod;
    private LocalDateTime startTime;
    private LocalDateTime endTime;
    private Integer quota;
    private Integer aiEnabled;
    private String aiPolicy;
    private Long ownerId;
    private Long deptId;
    private LocalDateTime publishedTime;
    @TableLogic
    private Integer deleted;
    private Long createBy;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}
