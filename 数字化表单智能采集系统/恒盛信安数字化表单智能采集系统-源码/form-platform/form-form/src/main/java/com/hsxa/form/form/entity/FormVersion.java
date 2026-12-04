package com.hsxa.form.form.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("form_version")
/**
 * FormVersion —— 表对应的实体类。字段多归多，但都是有用的，先留着吧，删了不知道哪天就要用。
 */
public class FormVersion {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long formId;
    private Integer versionNo;
    private String schemaJson;
    private Integer fieldCount;
    private String changeLog;
    private String status;
    private Long publishedBy;
    private LocalDateTime publishedTime;
    private Long createBy;
    private LocalDateTime createTime;
}
