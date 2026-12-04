package com.hsxa.form.form.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("form_share_link")
/**
 * FormShareLink —— 表对应的实体类。字段多归多，但都是有用的，先留着吧，删了不知道哪天就要用。
 */
public class FormShareLink {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long formId;
    private String name;
    private String tokenHash;
    private String passwordHash;
    private LocalDateTime expireTime;
    private Integer maxUses;
    private Integer usedCount;
    private String channel;
    private Integer status;
    private Long createBy;
    private LocalDateTime createTime;
}
