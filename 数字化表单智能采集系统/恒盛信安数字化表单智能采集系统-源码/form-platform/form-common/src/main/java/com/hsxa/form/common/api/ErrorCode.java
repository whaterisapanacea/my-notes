package com.hsxa.form.common.api;

/**
 * 业务错误码，跟 docs/08.12 那张表一一对应，改之前先去看文档，别拍脑袋。
 * 每个枚举我都写了业务码和 HTTP 状态码两个值，前端主要看业务码，
 * 网关和浏览器看 HTTP 状态码，两边都得对得上，不然联调又要扯皮。
 */
public enum ErrorCode {

    SUCCESS(0, 200, "success"),
    PARAM_ERROR(40001, 400, "参数校验失败"),
    FORM_VALIDATION_FAILED(40002, 400, "表单业务校验失败"),
    PUBLISH_VALIDATION_FAILED(40010, 400, "发布校验未通过"),
    UNAUTHORIZED(40101, 401, "未登录或令牌过期"),
    TOKEN_INVALID(40102, 401, "令牌无效"),
    FORBIDDEN(40301, 403, "无操作权限"),
    DATA_SCOPE_DENIED(40302, 403, "数据范围外"),
    SHARE_LINK_INVALID(40303, 403, "分享链接无效/过期"),
    ACCESS_PASSWORD_ERROR(40304, 403, "访问密码错误"),
    NOT_IN_WHITELIST(40305, 403, "不在白名单"),
    NOT_FOUND(40401, 404, "资源不存在"),
    CONFLICT(40901, 409, "状态冲突/版本冲突"),
    QUOTA_FULL(40902, 409, "名额已满"),
    DUPLICATE_SUBMISSION(40903, 409, "重复提交"),
    FORM_CLOSED(40904, 409, "表单已暂停/结束"),
    FILE_TOO_LARGE(41301, 413, "文件过大"),
    FILE_TYPE_UNSUPPORTED(41501, 415, "文件类型不支持"),
    RATE_LIMITED(42901, 429, "请求过于频繁"),
    INTERNAL_ERROR(50000, 500, "系统内部错误"),
    AI_UNAVAILABLE(50301, 503, "AI 服务不可用"),
    EXPORT_BUSY(50302, 503, "导出服务繁忙");

    private final int code;
    private final int httpStatus;
    private final String message;

    ErrorCode(int code, int httpStatus, String message) {
        // 这三个值都是死的，构造完就不让改了，所以上面都加了 final
        this.code = code;
        this.httpStatus = httpStatus;
        this.message = message;
    }

    public int getCode() {
        return code;
    }

    public int getHttpStatus() {
        return httpStatus;
    }

    public String getMessage() {
        return message;
    }
}
