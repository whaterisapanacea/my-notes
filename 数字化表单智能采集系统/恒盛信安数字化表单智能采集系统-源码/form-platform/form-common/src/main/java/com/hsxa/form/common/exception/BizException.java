package com.hsxa.form.common.exception;

import com.hsxa.form.common.api.ErrorCode;

/**
 * 业务异常。message 是直接返给前端的，所以千万别把堆栈、SQL、服务器路径塞进来。
 * 我刚写的时候图方便，把 SQL 拼进 message 里，被安全那边说了一顿，后来全改了。
 */
public class BizException extends RuntimeException {

    private final ErrorCode errorCode;
    private final Object data;

    public BizException(ErrorCode errorCode) {
        // 没传 message 就用错误码自带的，省事
        super(errorCode.getMessage());
        this.errorCode = errorCode;
        this.data = null;
    }

    public BizException(ErrorCode errorCode, String message) {
        super(message);
        this.errorCode = errorCode;
        this.data = null;
    }

    public BizException(ErrorCode errorCode, String message, Object data) {
        // data 一般是给前端定位用的，比如哪几个字段校验没过
        super(message);
        this.errorCode = errorCode;
        this.data = data;
    }

    public ErrorCode getErrorCode() {
        return errorCode;
    }

    public Object getData() {
        return data;
    }

    public static BizException notFound(String message) {
        BizException yiChang = new BizException(ErrorCode.NOT_FOUND, message);
        return yiChang;
    }

    public static BizException forbidden(String message) {
        BizException yiChang = new BizException(ErrorCode.FORBIDDEN, message);
        return yiChang;
    }

    public static BizException badRequest(String message) {
        BizException yiChang = new BizException(ErrorCode.PARAM_ERROR, message);
        return yiChang;
    }

    public static BizException conflict(String message) {
        // 版本冲突、状态冲突都走这个，别另起炉灶
        BizException yiChang = new BizException(ErrorCode.CONFLICT, message);
        return yiChang;
    }
}
