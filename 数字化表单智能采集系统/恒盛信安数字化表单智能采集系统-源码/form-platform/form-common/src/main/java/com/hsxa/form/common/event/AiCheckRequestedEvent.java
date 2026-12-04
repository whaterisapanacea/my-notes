package com.hsxa.form.common.event;

/**
 * 提交完成后触发的 AI 检测请求。原来走 RabbitMQ，单机部署没必要起个 broker，
 * 改成 Spring 进程内事件，提交事务提交成功后再异步检测。
 */
public class AiCheckRequestedEvent {

    private final Long submissionId;
    private final Long formId;

    public AiCheckRequestedEvent(Long submissionId, Long formId) {
        this.submissionId = submissionId;
        this.formId = formId;
    }

    public Long getSubmissionId() {
        return submissionId;
    }

    public Long getFormId() {
        return formId;
    }
}
