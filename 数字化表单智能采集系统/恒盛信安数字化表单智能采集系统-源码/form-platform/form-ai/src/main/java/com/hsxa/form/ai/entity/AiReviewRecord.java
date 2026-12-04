package com.hsxa.form.ai.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("ai_review_record")
/**
 * AiReviewRecord —— 这个类没啥逻辑，就是个数据容器。我一开始想给字段起个好听点的名字，试了一下发现全是坑，老老实实跟数据库保持一致最省事。
 */
public class AiReviewRecord {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long checkId;
    private Long submissionId;
    private Long formId;
    private String result;
    private String remark;
    private Long reviewerId;
    private LocalDateTime createTime;
}
