package com.hsxa.form.common.audit;

/**
 * 审计动作常量。登录、改权限、发布、导出、删除、AI 复核、改配置，都在这儿。
 * 别问为啥不写成枚举，问就是历史原因，一开始图省事用了 String，
 * 现在到处都在用，改枚举动静太大，先这么放着吧。
 */
public final class AuditActions {

    public static final String LOGIN = "LOGIN";
    public static final String LOGOUT = "LOGOUT";
    public static final String PASSWORD_CHANGE = "PASSWORD_CHANGE";
    public static final String PASSWORD_RESET = "PASSWORD_RESET";
    public static final String FORM_CREATE = "FORM_CREATE";
    public static final String FORM_UPDATE = "FORM_UPDATE";
    public static final String FORM_DELETE = "FORM_DELETE";
    public static final String FORM_PUBLISH = "FORM_PUBLISH";
    public static final String FORM_PAUSE = "FORM_PAUSE";
    public static final String FORM_ARCHIVE = "FORM_ARCHIVE";
    public static final String FORM_PERMISSION_CHANGE = "FORM_PERMISSION_CHANGE";
    public static final String SHARE_LINK_CREATE = "SHARE_LINK_CREATE";
    public static final String SHARE_LINK_UPDATE = "SHARE_LINK_UPDATE";
    public static final String SHARE_LINK_DELETE = "SHARE_LINK_DELETE";
    public static final String DATA_VIEW = "DATA_VIEW";
    public static final String DATA_UPDATE = "DATA_UPDATE";
    public static final String DATA_DELETE = "DATA_DELETE";
    public static final String DATA_EXPORT = "DATA_EXPORT";
    public static final String AI_REVIEW = "AI_REVIEW";
    public static final String CONFIG_CHANGE = "CONFIG_CHANGE";
    public static final String ACCESS_DENIED = "ACCESS_DENIED";

    private AuditActions() {
        // 工具类不让 new，虽然写了也没人真去 new
    }
}
