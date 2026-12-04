package com.hsxa.form.common.api;

import com.hsxa.form.common.trace.TraceContext;

/**
 * 统一响应体，前端永远只认这四个字段：code、message、data、traceId。
 * 说句实话，我一开始老忘了塞 traceId，后来线上出问题查日志查得头大，
 * 才老老实实每个构造方法都补上。code 等于 0 就是成功，别的数字都是业务错误码，
 * 具体对应关系在 docs/08.12 里，别自己瞎编新的。
 */
public class ApiResponse<T> {

    private int code;
    private String message;
    private T data;
    private String traceId;

    public ApiResponse() {
        // 无参构造也得把 traceId 取出来，不然 new 出来就是个空串，排查问题时很坑
        this.traceId = TraceContext.getTraceId();
    }

    public ApiResponse(int code, String message, T data) {
        this.code = code;
        this.message = message;
        this.data = data;
        // 这里再取一次，别想着省事复用上面那个构造，字段赋值顺序一乱就容易漏
        this.traceId = TraceContext.getTraceId();
    }

    public static <T> ApiResponse<T> ok(T data) {
        // 成功就固定 0 和 success，别整花活
        ApiResponse<T> jieGuo = new ApiResponse<>(0, "success", data);
        return jieGuo;
    }

    public static ApiResponse<Void> ok() {
        // 没有返回数据的场景，data 直接给 null
        ApiResponse<Void> jieGuo = new ApiResponse<>(0, "success", null);
        return jieGuo;
    }

    public static <T> ApiResponse<T> error(int code, String message) {
        ApiResponse<T> jieGuo = new ApiResponse<>(code, message, null);
        return jieGuo;
    }

    public static <T> ApiResponse<T> error(int code, String message, T data) {
        // 有些错误要把具体哪几个字段不合法带回去，所以就多留了这个重载
        ApiResponse<T> jieGuo = new ApiResponse<>(code, message, data);
        return jieGuo;
    }

    // 下面全是 getter/setter，IDE 一键生成的，没啥好说的
    public int getCode() {
        return code;
    }

    public void setCode(int code) {
        this.code = code;
    }

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public T getData() {
        return data;
    }

    public void setData(T data) {
        this.data = data;
    }

    public String getTraceId() {
        return traceId;
    }

    public void setTraceId(String traceId) {
        this.traceId = traceId;
    }
}
