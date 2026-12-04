package com.hsxa.form.security.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.hsxa.form.security.entity.SysRole;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

import java.util.List;

/**
 * 角色 Mapper。下面几条 SQL 都是手写的，字段名跟数据库对得很死，
 * 改表结构的时候记得回来一起改，不然启动不报错，一查就炸。
 */
@Mapper
public interface SysRoleMapper extends BaseMapper<SysRole> {

    @Select("SELECT r.* FROM sys_role r JOIN sys_user_role ur ON ur.role_id = r.id " +
            "WHERE ur.user_id = #{userId} AND r.deleted = 0 AND r.status = 1 ORDER BY r.id")
    List<SysRole> selectRolesByUserId(Long userId);

    @Select("SELECT DISTINCT rp.permission FROM sys_role_permission rp " +
            "JOIN sys_user_role ur ON ur.role_id = rp.role_id " +
            "JOIN sys_role r ON r.id = rp.role_id " +
            "WHERE ur.user_id = #{userId} AND r.deleted = 0 AND r.status = 1")
    List<String> selectPermissionsByUserId(Long userId);

    @Select("SELECT DISTINCT rp.permission FROM sys_role_permission rp " +
            "JOIN sys_role r ON r.id = rp.role_id WHERE rp.role_id = #{roleId} AND r.deleted = 0")
    List<String> selectPermissionsByRoleId(Long roleId);
}
