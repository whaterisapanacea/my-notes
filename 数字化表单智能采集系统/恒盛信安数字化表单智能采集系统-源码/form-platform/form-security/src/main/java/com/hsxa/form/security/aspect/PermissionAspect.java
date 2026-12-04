package com.hsxa.form.security.aspect;

import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.security.annotation.RequirePermission;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.security.model.CurrentUser;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Before;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * 权限注解的切面。方法执行之前先拦一道，没登录直接 401，没权限就 403。
 * 这块逻辑我一开始写反过，anyOf 和「全都要」搞混了，测试的时候才发现，尴尬。
 */
@Aspect
@Component
public class PermissionAspect {

    private static final Logger log = LoggerFactory.getLogger(PermissionAspect.class);

    @Before("@annotation(requirePermission)")
    public void check(RequirePermission requirePermission) {
        // 先从上下文里捞人，捞不到就是没登录
        CurrentUser dangQianYongHu = CurrentUserHolder.getOrNull();
        if (dangQianYongHu == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }

        // 注解里的值可能是 "a,b,c" 这种，先按逗号拆开
        String[] quanXianShuZu = requirePermission.value().split(",");
        boolean fangXing = false;
        for (int i = 0; i < quanXianShuZu.length; i++) {
            String yiGeQuanXian = quanXianShuZu[i];
            // 手写的人有时候会带空格，trim 一下保险
            String quKongGe = yiGeQuanXian.trim();
            if (requirePermission.anyOf()) {
                // 只要有一个满足就放行
                if (dangQianYongHu.hasPermission(quKongGe)) {
                    fangXing = true;
                    break;
                }
            } else if (!dangQianYongHu.hasPermission(quKongGe)) {
                // 要求全都有，缺一个就直接 break
                fangXing = false;
                break;
            } else {
                fangXing = true;
            }
        }

        if (!fangXing) {
            // 这条日志的格式别乱改，监控那边按这个抓的
            log.warn("access_denied userId={} username={} permission={}",
                    dangQianYongHu.getId(), dangQianYongHu.getUsername(), requirePermission.value());
            throw new BizException(ErrorCode.FORBIDDEN);
        }
    }
}
