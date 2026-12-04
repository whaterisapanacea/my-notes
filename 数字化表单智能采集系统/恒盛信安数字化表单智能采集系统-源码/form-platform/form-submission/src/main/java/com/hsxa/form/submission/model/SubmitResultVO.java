package com.hsxa.form.submission.model;

import lombok.Data;

import java.time.LocalDateTime;

@Data
/**
 * SubmitResultVO —— 返回给前端的一个视图对象，字段是挑过的，不是数据库里有啥就给啥，隐私那一块不能往外漏。
 */
public class SubmitResultVO {

    private Long submissionId;
    private String submissionNo;
    private LocalDateTime submittedAt;
    private String aiStatus;
    private String message;
    private boolean duplicated;
}
