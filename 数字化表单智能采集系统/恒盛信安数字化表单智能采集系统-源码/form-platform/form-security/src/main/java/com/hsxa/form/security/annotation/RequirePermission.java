package com.hsxa.form.security.annotation;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * 系统 RBAC 权限校验，写在方法上就行，例如 @RequirePermission("form:template:create")。
 * 多个权限用逗号隔开，默认是「全都要有」，想改成「有一个就行」就把 anyOf 设成 true。
 * 这个注解本身不干活，真正校验的是 PermissionAspect。
 */
@Target({ElementType.METHOD, ElementType.TYPE})
@Retention(RetentionPolicy.RUNTIME)
public @interface RequirePermission {

    String value();

    boolean anyOf() default false;
}
