package com.hsxa.form.submission.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("form_submission_value")
/**
 * FormSubmissionValue —— 这个类没啥逻辑，就是个数据容器。我一开始想给字段起个好听点的名字，试了一下发现全是坑，老老实实跟数据库保持一致最省事。
 */
public class FormSubmissionValue {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long submissionId;
    private Long formId;
    private String fieldKey;
    private String valueText;
    private BigDecimal valueNum;
    private LocalDateTime valueDate;
    private String valueJson;
}
