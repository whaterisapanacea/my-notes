package com.hsxa.form.form.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.form.entity.FormQueryView;

/**
 * 查询视图由 form-data 模块负责，此定义仅为 Schema 兼容保留。
 * 使用唯一名称并设为包内可见，避免与 com.hsxa.form.data.mapper.FormQueryViewMapper 发生同名 Bean 冲突。
 */
/**
 * FormQueryViewSchemaMapper —— Mapper 接口，就几行方法，SQL 基本都在注解里写死了。方法名千万别动，改了一片地方要跟着改。
 *
 * 说白了这接口就是个历史遗留，真正的查询在 form-data 那边做。
 * 我一开始没注意同名 Bean 的事，启动时直接冲突报错，排查了半天才改成包内可见。别再手贱把它改成 public 了。
 */
interface FormQueryViewSchemaMapper extends BaseMapper<FormQueryView> {
}
