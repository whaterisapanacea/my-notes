package com.hsxa.form.security.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.audit.AuditActions;
import com.hsxa.form.common.audit.AuditEvent;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.common.trace.TraceContext;
import com.hsxa.form.common.util.LocalCache;
import com.hsxa.form.security.config.SecurityProperties;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.security.entity.SysUser;
import com.hsxa.form.security.jwt.JwtService;
import com.hsxa.form.security.mapper.SysUserMapper;
import com.hsxa.form.security.model.AuthResponse;
import com.hsxa.form.security.model.ChangePasswordRequest;
import com.hsxa.form.security.model.CurrentUser;
import com.hsxa.form.security.model.LoginRequest;
import com.hsxa.form.security.model.ResetPasswordRequest;
import com.hsxa.form.security.model.UserInfo;
import io.jsonwebtoken.Claims;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.Map;
import java.util.regex.Pattern;

/**
 * 登录、刷新、退出、改密码、重置密码都在这儿。
 * 登录失败计数放进程内缓存 LocalCache，单机部署够用；以后要扩多实例再换回 Redis。
 * 认证相关的判断我一行都没敢乱动，只是把变量名换成看得懂的拼音，加了点注释。
 */
@Service
public class AuthService {

    private static final Logger log = LoggerFactory.getLogger(AuthService.class);
    private static final Pattern PASSWORD_PATTERN =
            Pattern.compile("^(?=.*[A-Za-z])(?=.*\\d).{8,64}$");

    private final SysUserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtService jwtService;
    private final UserPermissionService permissionService;
    private final SecurityProperties securityProperties;
    private final ApplicationEventPublisher eventPublisher;

    public AuthService(SysUserMapper userMapper, PasswordEncoder passwordEncoder, JwtService jwtService,
                       UserPermissionService permissionService,
                       SecurityProperties securityProperties, ApplicationEventPublisher eventPublisher) {
        this.userMapper = userMapper;
        this.passwordEncoder = passwordEncoder;
        this.jwtService = jwtService;
        this.permissionService = permissionService;
        this.securityProperties = securityProperties;
        this.eventPublisher = eventPublisher;
    }

    public AuthResponse login(LoginRequest request, String ip, String userAgent) {
        // 用户名前后的空格先去掉，不然用户复制粘贴带个空格就登不上，还以为密码错了
        String yongHuMing = request.getUsername().trim();
        // 失败计数按「用户名 + IP」记，光按用户名容易被别人拿来恶意锁号
        String shiBaiKey = securityProperties.getLoginFailPrefix() + yongHuMing + ":" + ip;

        long shiBaiCiShu = quShiBaiCiShu(shiBaiKey);
        if (shiBaiCiShu >= securityProperties.getLoginMaxFail()) {
            throw new BizException(ErrorCode.RATE_LIMITED,
                    "登录失败次数过多，请 " + securityProperties.getLoginLockMinutes() + " 分钟后重试");
        }

        // 按用户名查人，这里没加 status 条件，因为要区分「没这个人」和「人被禁了」
        LambdaQueryWrapper<SysUser> chaXunTiaoJian = new LambdaQueryWrapper<>();
        chaXunTiaoJian.eq(SysUser::getUsername, yongHuMing);
        SysUser yongHu = userMapper.selectOne(chaXunTiaoJian);

        if (yongHu == null || !passwordEncoder.matches(request.getPassword(), yongHu.getPasswordHash())) {
            // 用户不存在和密码错误返回同一句话，别让人家试出哪个用户名是存在的
            jiaShiBaiCiShu(shiBaiKey);

            Long shiBaiYongHuId;
            if (yongHu == null) {
                shiBaiYongHuId = null;
            } else {
                shiBaiYongHuId = yongHu.getId();
            }
            Object xiQing = Map.of("reason", "用户名或密码错误");
            faBuShenJi(AuditActions.LOGIN, shiBaiYongHuId, yongHuMing, "FAIL", xiQing, ip, userAgent);
            throw new BizException(ErrorCode.UNAUTHORIZED, "用户名或密码错误");
        }

        if (yongHu.getStatus() == null || yongHu.getStatus() != 1) {
            // 密码是对的但账号被禁了，这种也得记一笔审计
            Object xiQing = Map.of("reason", "账号已禁用");
            faBuShenJi(AuditActions.LOGIN, yongHu.getId(), yongHuMing, "FAIL", xiQing, ip, userAgent);
            throw new BizException(ErrorCode.UNAUTHORIZED, "账号已禁用，请联系管理员");
        }

        // 登录成功，失败计数清掉，省得攒够了下回又被锁
        qingShiBaiCiShu(shiBaiKey);
        yongHu.setLastLoginAt(LocalDateTime.now());
        yongHu.setLastLoginIp(ip);
        userMapper.updateById(yongHu);

        CurrentUser dangQianYongHu = permissionService.load(yongHu.getId());
        if (dangQianYongHu == null) {
            // 理论上不该发生，除非刚查完人就被删了或者被禁了
            throw new BizException(ErrorCode.UNAUTHORIZED, "账号状态异常");
        }
        faBuShenJi(AuditActions.LOGIN, yongHu.getId(), yongHuMing, "SUCCESS", null, ip, userAgent);
        return gouJianRenZhengFanHui(dangQianYongHu);
    }

    public AuthResponse refresh(String refreshToken) {
        if (!StringUtils.hasText(refreshToken)) {
            throw new BizException(ErrorCode.TOKEN_INVALID, "缺少刷新令牌");
        }
        try {
            Claims shengMing = jwtService.parse(refreshToken);
            String leiXing = shengMing.get("type", String.class);
            if (!JwtService.TYPE_REFRESH.equals(leiXing) || jwtService.isBlacklisted(shengMing.getId())) {
                throw new BizException(ErrorCode.TOKEN_INVALID, "刷新令牌无效");
            }
            Long yongHuId = Long.valueOf(shengMing.getSubject());
            CurrentUser dangQianYongHu = permissionService.load(yongHuId);
            if (dangQianYongHu == null) {
                throw new BizException(ErrorCode.TOKEN_INVALID, "用户不存在或已禁用");
            }
            // 刷新令牌旋转：旧的马上拉黑，一个令牌只能用一次
            jwtService.blacklist(refreshToken);
            return gouJianRenZhengFanHui(dangQianYongHu);
        } catch (BizException yiChang) {
            // 自己抛的异常原样往上扔，别被下面的 catch 吞了
            throw yiChang;
        } catch (Exception yiChang) {
            throw new BizException(ErrorCode.TOKEN_INVALID, "刷新令牌无效或已过期");
        }
    }

    public void logout(String accessToken, String refreshToken) {
        // 先看当前有没有人，退出接口本身是允许未登录调用的
        CurrentUser dangQianYongHu = CurrentUserHolder.getOrNull();
        jwtService.blacklist(accessToken);
        if (StringUtils.hasText(refreshToken)) {
            jwtService.blacklist(refreshToken);
        }
        if (dangQianYongHu != null) {
            faBuShenJi(AuditActions.LOGOUT, dangQianYongHu.getId(), dangQianYongHu.getUsername(),
                    "SUCCESS", null, null, null);
        }
    }

    public UserInfo me() {
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        return UserInfo.from(dangQianYongHu);
    }

    public void changePassword(ChangePasswordRequest request) {
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        SysUser kuYongHu = userMapper.selectById(dangQianYongHu.getId());
        if (kuYongHu == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "用户不存在");
        }
        // 先验原密码，防止别人捡到没退出的页面就把密码改了
        if (!passwordEncoder.matches(request.getOldPassword(), kuYongHu.getPasswordHash())) {
            throw new BizException(ErrorCode.PARAM_ERROR, "原密码不正确");
        }
        validatePassword(request.getNewPassword());
        if (passwordEncoder.matches(request.getNewPassword(), kuYongHu.getPasswordHash())) {
            throw new BizException(ErrorCode.PARAM_ERROR, "新密码不能与原密码相同");
        }
        kuYongHu.setPasswordHash(passwordEncoder.encode(request.getNewPassword()));
        kuYongHu.setPwdUpdatedAt(LocalDateTime.now());
        userMapper.updateById(kuYongHu);
        // 权限缓存里可能有旧信息，清一下，下次请求重新加载
        permissionService.evict(kuYongHu.getId());
        faBuShenJi(AuditActions.PASSWORD_CHANGE, kuYongHu.getId(), kuYongHu.getUsername(),
                "SUCCESS", null, null, null);
    }

    public void resetPassword(ResetPasswordRequest request) {
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        SysUser muBiaoYongHu = userMapper.selectById(request.getUserId());
        if (muBiaoYongHu == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "用户不存在");
        }
        validatePassword(request.getNewPassword());
        muBiaoYongHu.setPasswordHash(passwordEncoder.encode(request.getNewPassword()));
        muBiaoYongHu.setPwdUpdatedAt(LocalDateTime.now());
        userMapper.updateById(muBiaoYongHu);
        permissionService.evict(muBiaoYongHu.getId());
        Object xiQing = Map.of("targetUserId", muBiaoYongHu.getId(),
                "targetUsername", muBiaoYongHu.getUsername());
        faBuShenJi(AuditActions.PASSWORD_RESET, dangQianYongHu.getId(), dangQianYongHu.getUsername(),
                "SUCCESS", xiQing, null, null);
    }

    public void validatePassword(String password) {
        // 密码规则：8~64 位，字母和数字都得有，正则写在类头上了
        if (password == null || !PASSWORD_PATTERN.matcher(password).matches()) {
            throw new BizException(ErrorCode.PARAM_ERROR, "密码需为 8~64 位，且同时包含字母和数字");
        }
    }

    private AuthResponse gouJianRenZhengFanHui(CurrentUser user) {
        String fangWenLingPai = jwtService.createAccessToken(user.getId(), user.getUsername());
        String shuaXinLingPai = jwtService.createRefreshToken(user.getId(), user.getUsername());
        // 有效期让 JwtService 自己给，别在这儿再抄一份配置
        long youXiaoQi = jwtService.getAccessTtl();
        UserInfo yongHuXinXi = UserInfo.from(user);
        AuthResponse fanHui = new AuthResponse(fangWenLingPai, shuaXinLingPai, youXiaoQi, yongHuXinXi);
        return fanHui;
    }

    private long quShiBaiCiShu(String key) {
        String huanCunZhi = LocalCache.getInstance().get(key);
        if (huanCunZhi == null) {
            return 0;
        }
        return Long.parseLong(huanCunZhi);
    }

    private void jiaShiBaiCiShu(String key) {
        Long dangQianCiShu = LocalCache.getInstance().increment(key,
                securityProperties.getLoginLockMinutes() * 60);
        // 第一次失败才设过期时间：increment 里 ttl 传的是秒，分钟配置在这换算
        // 内部实现只在第一次（值从 0 到 1）时写 TTL，语义跟原来 Redis 版一致
        if (dangQianCiShu != null && dangQianCiShu == 1L) {
            LocalCache.getInstance().set(key, String.valueOf(dangQianCiShu),
                    securityProperties.getLoginLockMinutes() * 60);
        }
    }

    private void qingShiBaiCiShu(String key) {
        LocalCache.getInstance().delete(key);
    }

    private void faBuShenJi(String action, Long userId, String userName, String result,
                            Object detail, String ip, String userAgent) {
        // 审计统一走事件，别在这个类里直接写库，不然依赖就绕回去了
        AuditEvent shiJian = AuditEvent.builder()
                .traceId(TraceContext.getTraceId())
                .userId(userId)
                .userName(userName)
                .action(action)
                .resourceType("AUTH")
                .detail(detail)
                .ip(ip)
                .userAgent(userAgent)
                .result(result)
                .build();
        eventPublisher.publishEvent(shiJian);
    }
}
