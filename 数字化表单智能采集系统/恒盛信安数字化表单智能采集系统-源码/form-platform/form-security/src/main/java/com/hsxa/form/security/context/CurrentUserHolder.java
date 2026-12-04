package com.hsxa.form.security.context;

import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.security.model.CurrentUser;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;

/**
 * 当前登录用户的存取口子。业务代码别自己去摸 SecurityContextHolder，
 * 都从这里拿，以后要换实现也只改这一处。
 */
public final class CurrentUserHolder {

    private CurrentUserHolder() {
        // 工具类，别 new
    }

    public static CurrentUser get() {
        CurrentUser dangQianYongHu = getOrNull();
        if (dangQianYongHu == null) {
            // 理论上进到业务方法就已经登录了，走到这儿说明过滤器那边有问题
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return dangQianYongHu;
    }

    public static CurrentUser getOrNull() {
        Authentication renZheng = SecurityContextHolder.getContext().getAuthentication();
        if (renZheng != null && renZheng.getPrincipal() instanceof CurrentUser dangQianYongHu) {
            return dangQianYongHu;
        }
        // 没登录，或者 principal 是个字符串（匿名用户那种），都算没有
        return null;
    }

    public static Long userIdOrNull() {
        CurrentUser dangQianYongHu = getOrNull();
        if (dangQianYongHu == null) {
            return null;
        }
        return dangQianYongHu.getId();
    }
}
