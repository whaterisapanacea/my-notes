package com.hsxa.form.common.trace;

import org.slf4j.MDC;

/**
 * traceId 上下文。响应体里的 traceId 和响应头里的 X-Trace-Id 必须是同一个，
 * 不然前端报个错，我们拿着两个号去查日志，能查一晚上。
 */
public final class TraceContext {

    public static final String TRACE_ID = "traceId";
    public static final String HEADER = "X-Trace-Id";

    private TraceContext() {
        // 纯工具类，别 new
    }

    public static String getTraceId() {
        String zhi = MDC.get(TRACE_ID);
        // 没取到就返回空串，别返回 null，不然拼接的时候满屏 null
        if (zhi == null) {
            return "";
        }
        return zhi;
    }

    public static void setTraceId(String traceId) {
        // 直接丢 MDC 里，日志框架会自动带上
        MDC.put(TRACE_ID, traceId);
    }

    public static void clear() {
        // 一定要记得清，线程池会复用线程，不清就串号了
        MDC.remove(TRACE_ID);
    }
}
