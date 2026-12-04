package com.hsxa.form.security.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.security.entity.SysUser;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

/**
 * 用户 Mapper。除了自带的 CRUD，就多了一个查部门名的。
 * 其实可以在 UserPermissionService 里用 SysDeptMapper 查，但当时图快就写这儿了。
 */
@Mapper
public interface SysUserMapper extends BaseMapper<SysUser> {

    @Select("SELECT d.name FROM sys_dept d WHERE d.id = #{deptId} AND d.deleted = 0")
    String selectDeptName(Long deptId);
}
