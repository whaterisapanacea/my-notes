package com.hsxa.form.submission.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("form_submission")
/**
 * FormSubmission —— 表对应的实体类。字段多归多，但都是有用的，先留着吧，删了不知道哪天就要用。
 */
public class FormSubmission {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long formId;
    private Long formVersionId;
    private String submissionNo;
    private String dataJson;
    private Long submitterId;
    private String submitterName;
    private Long submitterDeptId;
    private String submitterPhoneHash;
    private String submitterIp;
    private String userAgent;
    private String deviceId;
    private String channel;
    private Integer durationMs;
    private String status;
    private BigDecimal aiScore;
    private String aiLevel;
    private String aiStatus;
    private String reviewStatus;
    private String clientToken;
    private String source;
    @TableLogic
    private Integer deleted;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}
