package com.hsxa.form.security.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 角色和权限的关联表，一个角色能挂一堆权限码。
 * 这张表没有逻辑删除字段，删就直接删，别问我为啥，建表的时候就这么定的。
 */
@Data
@TableName("sys_role_permission")
public class SysRolePermission {

    @TableId(type = IdType.AUTO)
    private Long id;
    private Long roleId;
    private String permission;
}
