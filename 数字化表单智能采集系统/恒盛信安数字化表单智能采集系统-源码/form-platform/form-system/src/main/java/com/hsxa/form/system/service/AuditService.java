package com.hsxa.form.system.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.hsxa.form.common.api.PageResult;
import com.hsxa.form.common.audit.AuditEvent;
import com.hsxa.form.common.trace.TraceContext;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.system.entity.LogAudit;
import com.hsxa.form.system.mapper.LogAuditMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;

/**
 * 审计日志：只追加，不提供修改/删除接口。保留期由归档任务负责（≥180 天）。
 */
@Service
/**
 * AuditService —— 这块业务说复杂也不复杂，就是步骤多了点。拆开看每个方法其实都挺直白的。
 */
public class AuditService {

    private static final Logger log = LoggerFactory.getLogger(AuditService.class);

    private final LogAuditMapper auditMapper;

    public AuditService(LogAuditMapper auditMapper) {
        this.auditMapper = auditMapper;
    }

    @EventListener
    public void onAuditEvent(AuditEvent event) {
        record(event);
    }

    public void record(AuditEvent event) {
        try {
            LogAudit audit = new LogAudit();
            audit.setTraceId(StringUtils.hasText(event.getTraceId())
                    ? event.getTraceId() : TraceContext.getTraceId());
            audit.setUserId(event.getUserId());
            audit.setUserName(event.getUserName());
            audit.setAction(event.getAction());
            audit.setResourceType(event.getResourceType());
            audit.setResourceId(event.getResourceId());
            audit.setDetail(event.getDetail() == null ? null : JsonUtils.toJson(event.getDetail()));
            audit.setIp(event.getIp());
            audit.setUserAgent(event.getUserAgent());
            audit.setResult(event.getResult() == null ? "SUCCESS" : event.getResult());
            audit.setCostMs(event.getCostMs());
            audit.setCreateTime(LocalDateTime.now());
            auditMapper.insert(audit);
        } catch (Exception ex) {
            // 审计失败不阻断业务，但必须告警，避免静默丢失
            log.error("审计日志写入失败 action={} userId={}", event.getAction(), event.getUserId(), ex);
        }
    }

    public PageResult<LogAudit> query(long page, long size, Long userId, String action,
                                      String result, LocalDateTime start, LocalDateTime end) {
        LambdaQueryWrapper<LogAudit> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(userId != null, LogAudit::getUserId, userId)
                .eq(StringUtils.hasText(action), LogAudit::getAction, action)
                .eq(StringUtils.hasText(result), LogAudit::getResult, result)
                .ge(start != null, LogAudit::getCreateTime, start)
                .le(end != null, LogAudit::getCreateTime, end)
                .orderByDesc(LogAudit::getId);
        Page<LogAudit> resultPage = auditMapper.selectPage(new Page<>(page, size), wrapper);
        return new PageResult<>(page, size, resultPage.getTotal(), resultPage.getRecords());
    }
}
