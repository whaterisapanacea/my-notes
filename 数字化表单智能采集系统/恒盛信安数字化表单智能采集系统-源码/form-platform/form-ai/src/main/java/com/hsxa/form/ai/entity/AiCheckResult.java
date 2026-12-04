package com.hsxa.form.ai.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
@TableName("ai_check_result")
/**
 * AiCheckResult —— 表对应的实体类。字段多归多，但都是有用的，先留着吧，删了不知道哪天就要用。
 */
public class AiCheckResult {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long submissionId;
    private Long formId;
    private String status;
    private BigDecimal score;
    private String level;
    private String categories;
    private String reasons;
    private String signals;
    private String model;
    private String promptVersion;
    private Integer latencyMs;
    private Integer tokenUsage;
    private String errorMsg;
    private String reviewStatus;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}
