package com.hsxa.form.security.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.security.entity.SysUserRole;
import org.apache.ibatis.annotations.Mapper;

/**
 * 用户角色关联 Mapper，没什么好说的，全是 MyBatis-Plus 给的。
 */
@Mapper
public interface SysUserRoleMapper extends BaseMapper<SysUserRole> {
}
