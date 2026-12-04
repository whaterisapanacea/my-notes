package com.hsxa.form.form.model;

import lombok.Data;

import java.time.LocalDateTime;

@Data
/**
 * FormListItemVO —— 接口进出用的一个对象，字段就是 JSON 里那几个 key。前端照着这个取数据，名字别乱改，不然页面上一片空白。
 */
public class FormListItemVO {

    private Long id;
    private String code;
    private String name;
    private String description;
    private String status;
    private String accessMode;
    private Long currentVersionId;
    private Long ownerId;
    private String ownerName;
    private Long deptId;
    private String deptName;
    private Long submissionCount;
    private Integer aiEnabled;
    private String aiPolicy;
    private LocalDateTime publishedTime;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
    private Long revision;
}
