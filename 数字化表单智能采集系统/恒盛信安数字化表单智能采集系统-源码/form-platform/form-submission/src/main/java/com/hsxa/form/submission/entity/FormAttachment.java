package com.hsxa.form.submission.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("form_attachment")
/**
 * FormAttachment —— 表对应的实体类。字段多归多，但都是有用的，先留着吧，删了不知道哪天就要用。
 */
public class FormAttachment {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long formId;
    private Long submissionId;
    private String fieldKey;
    private String fileName;
    private String fileKey;
    private Long fileSize;
    private String contentType;
    private String sha256;
    private String status;
    private Long createBy;
    private LocalDateTime createTime;
}
