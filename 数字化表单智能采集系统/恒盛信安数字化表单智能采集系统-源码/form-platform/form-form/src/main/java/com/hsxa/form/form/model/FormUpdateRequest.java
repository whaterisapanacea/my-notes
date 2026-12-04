package com.hsxa.form.form.model;

import java.time.LocalDateTime;

/**
 * FormUpdateRequest —— 传参用的 DTO，字段含义看名字基本能猜出来。校验啥的不在这儿做，交给上游去管。
 */
public class FormUpdateRequest {

    private String name;
    private String description;
    private String accessMode;
    private String accessPassword;
    private Integer submitLimit;
    private String limitPeriod;
    private LocalDateTime startTime;
    private LocalDateTime endTime;
    private Integer quota;
    private Boolean aiEnabled;
    private String aiPolicy;

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public String getAccessMode() {
        return accessMode;
    }

    public void setAccessMode(String accessMode) {
        this.accessMode = accessMode;
    }

    public String getAccessPassword() {
        return accessPassword;
    }

    public void setAccessPassword(String accessPassword) {
        this.accessPassword = accessPassword;
    }

    public Integer getSubmitLimit() {
        return submitLimit;
    }

    public void setSubmitLimit(Integer submitLimit) {
        this.submitLimit = submitLimit;
    }

    public String getLimitPeriod() {
        return limitPeriod;
    }

    public void setLimitPeriod(String limitPeriod) {
        this.limitPeriod = limitPeriod;
    }

    public LocalDateTime getStartTime() {
        return startTime;
    }

    public void setStartTime(LocalDateTime startTime) {
        this.startTime = startTime;
    }

    public LocalDateTime getEndTime() {
        return endTime;
    }

    public void setEndTime(LocalDateTime endTime) {
        this.endTime = endTime;
    }

    public Integer getQuota() {
        return quota;
    }

    public void setQuota(Integer quota) {
        this.quota = quota;
    }

    public Boolean getAiEnabled() {
        return aiEnabled;
    }

    public void setAiEnabled(Boolean aiEnabled) {
        this.aiEnabled = aiEnabled;
    }

    public String getAiPolicy() {
        return aiPolicy;
    }

    public void setAiPolicy(String aiPolicy) {
        this.aiPolicy = aiPolicy;
    }
}
