package com.hsxa.form.security.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.common.util.LocalCache;
import com.hsxa.form.security.entity.SysRole;
import com.hsxa.form.security.entity.SysUser;
import com.hsxa.form.security.mapper.SysRoleMapper;
import com.hsxa.form.security.mapper.SysUserMapper;
import com.hsxa.form.security.model.CurrentUser;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ThreadLocalRandom;

/**
 * 用户权限装配和缓存。缓存 TTL 是 5 分钟再加一点随机抖动，
 * 加抖动是为了别让一堆 key 同时过期，那一下全打到数据库上，数据库要骂人。
 * 权限一改就主动清缓存，等自然过期太慢了。
 */
@Service
public class UserPermissionService {

    private static final Logger log = LoggerFactory.getLogger(UserPermissionService.class);
    private static final String CACHE_PREFIX = "auth:user:";

    private final SysUserMapper userMapper;
    private final SysRoleMapper roleMapper;

    public UserPermissionService(SysUserMapper userMapper, SysRoleMapper roleMapper) {
        this.userMapper = userMapper;
        this.roleMapper = roleMapper;
    }

    public CurrentUser load(Long userId) {
        String huanCunKey = CACHE_PREFIX + userId;
        try {
            String huanCunZhi = LocalCache.getInstance().get(huanCunKey);
            if (StringUtils.hasText(huanCunZhi)) {
                // 缓存里有就直接反序列化返回，能省一次查库
                CurrentUser huanCunYongHu = JsonUtils.fromJson(huanCunZhi, CurrentUser.class);
                return huanCunYongHu;
            }
        } catch (Exception yiChang) {
            // 缓存坏了不能影响登录，记个日志继续查库
            log.warn("权限缓存读取失败，降级查库 userId={}", userId);
        }

        // 这里必须带 status = 1，被禁用的用户不能放进来
        LambdaQueryWrapper<SysUser> chaXunTiaoJian = new LambdaQueryWrapper<>();
        chaXunTiaoJian.eq(SysUser::getId, userId);
        chaXunTiaoJian.eq(SysUser::getStatus, 1);
        SysUser yongHu = userMapper.selectOne(chaXunTiaoJian);
        if (yongHu == null) {
            return null;
        }

        CurrentUser dangQianYongHu = new CurrentUser();
        dangQianYongHu.setId(yongHu.getId());
        dangQianYongHu.setUsername(yongHu.getUsername());
        dangQianYongHu.setRealName(yongHu.getRealName());
        dangQianYongHu.setDeptId(yongHu.getDeptId());
        // 部门名单独查一下，sys_user 表里只存了 deptId
        String buMenMing = userMapper.selectDeptName(yongHu.getDeptId());
        dangQianYongHu.setDeptName(buMenMing);
        dangQianYongHu.setAvatar(yongHu.getAvatar());
        dangQianYongHu.setEmail(yongHu.getEmail());

        List<SysRole> jiaoSeLieBiao = roleMapper.selectRolesByUserId(userId);
        // 用 LinkedHashSet 是为了顺序稳定，前端展示角色的时候不至于每次刷新都换位置
        Set<String> jiaoSeBianMaJi = new LinkedHashSet<>();
        Set<Long> jiaoSeIdJi = new LinkedHashSet<>();
        for (SysRole jiaoSe : jiaoSeLieBiao) {
            jiaoSeBianMaJi.add(jiaoSe.getCode());
            jiaoSeIdJi.add(jiaoSe.getId());
        }
        dangQianYongHu.setRoles(jiaoSeBianMaJi);
        dangQianYongHu.setRoleIds(jiaoSeIdJi);

        List<String> quanXianLieBiao = roleMapper.selectPermissionsByUserId(userId);
        dangQianYongHu.setPermissions(new LinkedHashSet<>(quanXianLieBiao));
        // 超级管理员是写死的角色编码，跟数据库里那条初始化数据对应
        dangQianYongHu.setSuperAdmin(jiaoSeBianMaJi.contains("SUPER_ADMIN"));

        try {
            long guoQiMiao = 300 + ThreadLocalRandom.current().nextInt(30);
            String json = JsonUtils.toJson(dangQianYongHu);
            LocalCache.getInstance().set(huanCunKey, json, guoQiMiao);
        } catch (Exception yiChang) {
            // 写缓存失败无所谓，下次再查库就是了
            log.warn("权限缓存写入失败 userId={}", userId);
        }
        return dangQianYongHu;
    }

    public void evict(Long userId) {
        try {
            String huanCunKey = CACHE_PREFIX + userId;
            LocalCache.getInstance().delete(huanCunKey);
        } catch (Exception yiChang) {
            log.warn("权限缓存清除失败 userId={}", userId);
        }
    }

    public void evictAll() {
        try {
            // keys 命令在数据量大的时候会阻塞，但这里 key 不多，先这么用着
            LocalCache.getInstance().deleteByPrefix(CACHE_PREFIX);
        } catch (Exception yiChang) {
            log.warn("权限缓存批量清除失败", yiChang);
        }
    }

    public CurrentUser fromJson(String json) {
        // 有些地方拿到的是字符串，懒得再写一遍，就留了这个方法
        return JsonUtils.fromJson(json, new TypeReference<>() {
        });
    }
}
