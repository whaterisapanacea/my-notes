package com.hsxa.form.security.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.security.entity.SysDept;
import org.apache.ibatis.annotations.Mapper;

/**
 * 部门 Mapper，目前全是 BaseMapper 自带的方法，没写自定义 SQL。
 * 以后要查部门树再说，现在够用。
 */
@Mapper
public interface SysDeptMapper extends BaseMapper<SysDept> {
}
