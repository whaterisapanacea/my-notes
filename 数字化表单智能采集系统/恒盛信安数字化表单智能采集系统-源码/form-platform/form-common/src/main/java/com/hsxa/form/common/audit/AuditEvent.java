package com.hsxa.form.common.audit;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * 审计事件。业务模块只管把事件发出来，真正落库是 form-system 那边干的。
 * 这么拆是为了不让各个模块都去依赖 system，不然循环依赖能把人绕死。
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AuditEvent {

    private String traceId;
    private Long userId;
    private String userName;
    private String action;
    private String resourceType;
    private String resourceId;
    private Object detail;
    private String ip;
    private String userAgent;
    private String result;
    private Integer costMs;

    public static AuditEvent of(String action, Long userId, String userName, String result) {
        // 大部分场景就这四个字段，写个快捷方法省得每次都 builder 一大串
        AuditEvent shiJian = AuditEvent.builder()
                .action(action)
                .userId(userId)
                .userName(userName)
                .result(result)
                .build();
        return shiJian;
    }
}
