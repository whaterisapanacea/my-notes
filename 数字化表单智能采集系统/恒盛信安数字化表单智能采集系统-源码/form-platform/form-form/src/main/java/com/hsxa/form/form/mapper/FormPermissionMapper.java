package com.hsxa.form.form.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.form.entity.FormPermission;
import org.apache.ibatis.annotations.Mapper;

@Mapper
/**
 * FormPermissionMapper —— Mapper 接口，就几行方法，SQL 基本都在注解里写死了。方法名千万别动，改了一片地方要跟着改。
 */
public interface FormPermissionMapper extends BaseMapper<FormPermission> {
}
