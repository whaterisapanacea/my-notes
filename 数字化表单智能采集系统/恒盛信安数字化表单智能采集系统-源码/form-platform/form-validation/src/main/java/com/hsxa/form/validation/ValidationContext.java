package com.hsxa.form.validation;

import java.util.Map;
import java.util.function.BiPredicate;
import java.util.function.Function;

/**
 * 服务端复核上下文。唯一性检查是提交模块注入进来的，文件存在性检查是存储模块注入的。
 *
 * 这么绕一下是为了别让校验模块反过来依赖提交模块，不然模块之间就成环了，
 * 编译能过，但以后拆服务的时候会想哭。
 */
public final class ValidationContext {

    /**
     * (字段 key, 字段值集合) -> 是否已存在。fields 为组合唯一字段列表。
     */
    private final BiPredicate<String, Map<String, Object>> weiYiJianChaQi;

    /**
     * 文件元信息 -> 是否存在。默认只做结构校验。
     */
    private final Function<Map<String, Object>, Boolean> wenJianJianChaQi;

    public ValidationContext() {
        this(null, null);
    }

    public ValidationContext(BiPredicate<String, Map<String, Object>> uniqueChecker,
                             Function<Map<String, Object>, Boolean> fileChecker) {
        this.weiYiJianChaQi = uniqueChecker;
        this.wenJianJianChaQi = fileChecker;
    }

    public boolean uniqueExists(String fieldKey, Map<String, Object> values) {
        // 没注入检查器就当没有重复，别空指针
        if (weiYiJianChaQi == null) {
            return false;
        }
        return weiYiJianChaQi.test(fieldKey, values);
    }

    public boolean fileExists(Map<String, Object> file) {
        // 没注入文件检查器的时候默认文件都在，这样单元测试不用造一堆假文件
        if (wenJianJianChaQi == null) {
            return true;
        }
        return Boolean.TRUE.equals(wenJianJianChaQi.apply(file));
    }

    public static ValidationContext of(BiPredicate<String, Map<String, Object>> uniqueChecker) {
        return new ValidationContext(uniqueChecker, null);
    }
}
