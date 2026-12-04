package com.hsxa.form.form.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("form_query_view")
/**
 * FormQueryView —— 表对应的实体类。字段多归多，但都是有用的，先留着吧，删了不知道哪天就要用。
 */
public class FormQueryView {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long formId;
    private String name;
    private String queryJson;
    private Integer shared;
    private Long ownerId;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}
