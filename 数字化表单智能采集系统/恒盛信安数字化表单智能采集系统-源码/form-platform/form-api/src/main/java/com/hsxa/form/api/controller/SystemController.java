package com.hsxa.form.api.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.hsxa.form.common.api.ApiResponse;
import com.hsxa.form.security.annotation.RequirePermission;
import com.hsxa.form.security.entity.SysDept;
import com.hsxa.form.security.entity.SysRole;
import com.hsxa.form.security.entity.SysUser;
import com.hsxa.form.security.mapper.SysDeptMapper;
import com.hsxa.form.security.mapper.SysRoleMapper;
import com.hsxa.form.security.mapper.SysUserMapper;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.system.entity.SysConfig;
import com.hsxa.form.system.service.AuditService;
import com.hsxa.form.system.service.ConfigService;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/system")
/**
 * SystemController —— Controller，前端调的接口都在这儿。URL 路径和参数名别动，前端写死了的。
 */
public class SystemController {

    private final SysUserMapper userMapper;
    private final SysRoleMapper roleMapper;
    private final SysDeptMapper deptMapper;
    private final AuditService auditService;
    private final ConfigService configService;

    public SystemController(SysUserMapper userMapper, SysRoleMapper roleMapper, SysDeptMapper deptMapper,
                            AuditService auditService, ConfigService configService) {
        this.userMapper = userMapper;
        this.roleMapper = roleMapper;
        this.deptMapper = deptMapper;
        this.auditService = auditService;
        this.configService = configService;
    }

    @GetMapping("/users")
    @RequirePermission("system:user:view")
    public ApiResponse<List<SysUser>> users(@RequestParam(required = false) String keyword) {
        LambdaQueryWrapper<SysUser> wrapper = new LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getStatus, 1)
                .orderByAsc(SysUser::getId);
        if (StringUtils.hasText(keyword)) {
            wrapper.and(w -> w.like(SysUser::getUsername, keyword).or().like(SysUser::getRealName, keyword));
        }
        wrapper.select(SysUser::getId, SysUser::getUsername, SysUser::getRealName,
                SysUser::getDeptId, SysUser::getEmail, SysUser::getStatus);
        return ApiResponse.ok(userMapper.selectList(wrapper));
    }

    @GetMapping("/roles")
    @RequirePermission("system:role:view")
    public ApiResponse<List<SysRole>> roles() {
        return ApiResponse.ok(roleMapper.selectList(new LambdaQueryWrapper<SysRole>()
                .eq(SysRole::getStatus, 1).orderByAsc(SysRole::getId)));
    }

    @GetMapping("/depts")
    public ApiResponse<List<SysDept>> depts() {
        return ApiResponse.ok(deptMapper.selectList(new LambdaQueryWrapper<SysDept>()
                .eq(SysDept::getStatus, 1).orderByAsc(SysDept::getSortNo)));
    }

    @GetMapping("/audit/logs")
    @RequirePermission("system:audit:view")
    public ApiResponse<?> auditLogs(@RequestParam(defaultValue = "1") int page,
                                    @RequestParam(defaultValue = "20") int size,
                                    @RequestParam(required = false) Long userId,
                                    @RequestParam(required = false) String action,
                                    @RequestParam(required = false) String result,
                                    @RequestParam(required = false) LocalDateTime start,
                                    @RequestParam(required = false) LocalDateTime end) {
        return ApiResponse.ok(auditService.query(page, size, userId, action, result, start, end));
    }

    @GetMapping("/configs")
    @RequirePermission("system:config:view")
    public ApiResponse<List<SysConfig>> configs() {
        return ApiResponse.ok(configService.list());
    }

    @PutMapping("/configs")
    @RequirePermission("system:config:update")
    public ApiResponse<Void> updateConfig(@RequestBody Map<String, Object> body) {
        String key = String.valueOf(body.get("configKey"));
        String value = String.valueOf(body.get("configValue"));
        configService.update(key, value, CurrentUserHolder.userIdOrNull());
        return ApiResponse.ok();
    }
}
