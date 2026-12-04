package com.hsxa.form.form.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.audit.AuditActions;
import com.hsxa.form.common.audit.AuditEvent;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.common.trace.TraceContext;
import com.hsxa.form.form.entity.FormShareLink;
import com.hsxa.form.form.entity.FormTemplate;
import com.hsxa.form.form.mapper.FormShareLinkMapper;
import com.hsxa.form.form.model.ShareLinkCreateRequest;
import com.hsxa.form.form.model.ShareLinkVO;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.security.model.CurrentUser;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Base64;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 分享链接相关的逻辑。
 *
 * 有个事得记清楚了：token 的原文只在创建的时候返回一次，数据库里只存 SHA-256。
 * 所以链接丢了就只能重新生成，别想着从库里捞出来，捞不出来的。
 * 使用次数是提交成功的时候原子加一，靠 SQL 的 where 条件兜住并发。
 */
@Service
public class ShareLinkService {

    // SecureRandom 别换成 Random，这玩意儿是拿来生成 token 的，不能省这点性能
    private static final SecureRandom RANDOM = new SecureRandom();

    // 32 字节差不多够了，再长 URL 就不好看了
    private static final int TOKEN_BYTES = 32;

    private final FormShareLinkMapper linkMapper;
    private final FormService formService;
    private final FormAccessService accessService;
    private final PasswordEncoder passwordEncoder;
    private final ApplicationEventPublisher eventPublisher;
    private final String baseUrl;

    public ShareLinkService(FormShareLinkMapper linkMapper, FormService formService,
                            FormAccessService accessService, PasswordEncoder passwordEncoder,
                            ApplicationEventPublisher eventPublisher,
                            @Value("${app.share.base-url:http://localhost:5173}") String baseUrl) {
        this.linkMapper = linkMapper;
        this.formService = formService;
        this.accessService = accessService;
        this.passwordEncoder = passwordEncoder;
        this.eventPublisher = eventPublisher;

        // 配置里可能带结尾斜杠，先去掉，不然后面拼出来的 URL 会有两个斜杠
        if (baseUrl.endsWith("/")) {
            this.baseUrl = baseUrl.substring(0, baseUrl.length() - 1);
        } else {
            this.baseUrl = baseUrl;
        }
    }

    public List<ShareLinkVO> list(Long formId) {
        FormTemplate biaoDan = formService.findForm(formId);
        accessService.requirePermissionManage(biaoDan, CurrentUserHolder.get());

        LambdaQueryWrapper<FormShareLink> chaXun = new LambdaQueryWrapper<>();
        chaXun.eq(FormShareLink::getFormId, formId);
        chaXun.orderByDesc(FormShareLink::getCreateTime);
        List<FormShareLink> lianJieLieBiao = linkMapper.selectList(chaXun);

        List<ShareLinkVO> jieGuo = new ArrayList<>();
        for (FormShareLink lianJie : lianJieLieBiao) {
            // 列表里不返回 token，那玩意儿只有创建的时候能看一次
            jieGuo.add(zhuanVO(lianJie, null));
        }
        return jieGuo;
    }

    @Transactional
    public ShareLinkVO create(Long formId, ShareLinkCreateRequest request) {
        FormTemplate biaoDan = formService.findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requirePermissionManage(biaoDan, dangQianYongHu);

        // 创建的时候名称必填，其他字段按规则校验
        yanZhengCanShu(request, true);

        FormShareLink lianJie = new FormShareLink();
        lianJie.setFormId(formId);
        lianJie.setName(request.getName().trim());
        lianJie.setPasswordHash(jiaMiMiMa(request.getPassword()));
        lianJie.setExpireTime(request.getExpireTime());

        // maxUses 没传就按 0 处理，0 表示不限次数
        if (request.getMaxUses() == null) {
            lianJie.setMaxUses(0);
        } else {
            lianJie.setMaxUses(request.getMaxUses());
        }

        lianJie.setUsedCount(0);
        lianJie.setChannel(quKongZhuanNull(request.getChannel()));
        lianJie.setStatus(1);
        lianJie.setCreateBy(dangQianYongHu.getId());
        lianJie.setCreateTime(LocalDateTime.now());

        // token 得保证唯一，撞了会自动重试，具体看下面那个方法
        String token = chaRuWeiYiToken(lianJie);

        Map<String, Object> shenJiNeiRong = new LinkedHashMap<>();
        shenJiNeiRong.put("name", lianJie.getName());
        shenJiNeiRong.put("channel", lianJie.getChannel());
        shenJiNeiRong.put("maxUses", lianJie.getMaxUses());
        jiLuShenJi(AuditActions.SHARE_LINK_CREATE, formId, shenJiNeiRong);

        // 这里把原文 token 返回给前端，就这一次机会
        return zhuanVO(lianJie, token);
    }

    @Transactional
    public ShareLinkVO update(Long formId, Long linkId, ShareLinkCreateRequest request) {
        FormTemplate biaoDan = formService.findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requirePermissionManage(biaoDan, dangQianYongHu);

        FormShareLink lianJie = zhaoLianJie(formId, linkId);

        // 更新的时候名称不是必填，传了才改
        yanZhengCanShu(request, false);

        if (StringUtils.hasText(request.getName())) {
            lianJie.setName(request.getName().trim());
        }
        if (request.getExpireTime() != null) {
            lianJie.setExpireTime(request.getExpireTime());
        }
        if (request.getMaxUses() != null) {
            // 已经用掉的次数不能被新上限盖过去，不然数据就乱了
            if (request.getMaxUses() > 0 && request.getMaxUses() < lianJie.getUsedCount()) {
                throw new BizException(ErrorCode.PARAM_ERROR, "最大使用次数不能小于已使用次数");
            }
            lianJie.setMaxUses(request.getMaxUses());
        }
        if (request.getPassword() != null) {
            // 传空字符串表示把密码去掉，不是改成空密码
            if (request.getPassword().isBlank()) {
                lianJie.setPasswordHash(null);
            } else {
                lianJie.setPasswordHash(jiaMiMiMa(request.getPassword()));
            }
        }
        if (request.getChannel() != null) {
            lianJie.setChannel(quKongZhuanNull(request.getChannel()));
        }
        if (request.getStatus() != null) {
            if (request.getStatus() != 0 && request.getStatus() != 1) {
                throw new BizException(ErrorCode.PARAM_ERROR, "链接状态只能为 0 或 1");
            }
            lianJie.setStatus(request.getStatus());
        }

        linkMapper.updateById(lianJie);

        Map<String, Object> shenJiNeiRong = new LinkedHashMap<>();
        shenJiNeiRong.put("name", lianJie.getName());
        shenJiNeiRong.put("status", lianJie.getStatus());
        shenJiNeiRong.put("maxUses", lianJie.getMaxUses());
        jiLuShenJi(AuditActions.SHARE_LINK_UPDATE, formId, shenJiNeiRong);

        return zhuanVO(lianJie, null);
    }

    @Transactional
    public void delete(Long formId, Long linkId) {
        FormTemplate biaoDan = formService.findForm(formId);
        CurrentUser dangQianYongHu = CurrentUserHolder.get();
        accessService.requirePermissionManage(biaoDan, dangQianYongHu);

        FormShareLink lianJie = zhaoLianJie(formId, linkId);

        // 物理删除，链接这东西删了就删了，留着反而有风险
        linkMapper.deleteById(linkId);

        jiLuShenJi(AuditActions.SHARE_LINK_DELETE, formId, Map.of("name", lianJie.getName()));
    }

    /**
     * 按原始 token 查找可用链接。统一报错，避免泄露表单是否存在。
     */
    public FormShareLink resolveByToken(String token) {
        if (!StringUtils.hasText(token)) {
            throw new BizException(ErrorCode.SHARE_LINK_INVALID);
        }

        // 库里存的是 hash，所以先把传进来的 token 也 hash 一下再查
        String tokenHaXi = suanSha256(token.trim());

        LambdaQueryWrapper<FormShareLink> chaXun = new LambdaQueryWrapper<>();
        chaXun.eq(FormShareLink::getTokenHash, tokenHaXi);
        FormShareLink lianJie = linkMapper.selectOne(chaXun);

        // 下面这些情况统统报同一个错，别给攻击者试探的机会
        if (lianJie == null || !Integer.valueOf(1).equals(lianJie.getStatus())) {
            throw new BizException(ErrorCode.SHARE_LINK_INVALID);
        }

        LocalDateTime xianZai = LocalDateTime.now();
        if (lianJie.getExpireTime() != null && !lianJie.getExpireTime().isAfter(xianZai)) {
            throw new BizException(ErrorCode.SHARE_LINK_INVALID);
        }

        int zuiDaCiShu;
        if (lianJie.getMaxUses() == null) {
            zuiDaCiShu = 0;
        } else {
            zuiDaCiShu = lianJie.getMaxUses();
        }

        int yiYongCiShu;
        if (lianJie.getUsedCount() == null) {
            yiYongCiShu = 0;
        } else {
            yiYongCiShu = lianJie.getUsedCount();
        }

        if (zuiDaCiShu > 0 && yiYongCiShu >= zuiDaCiShu) {
            throw new BizException(ErrorCode.SHARE_LINK_INVALID);
        }

        return lianJie;
    }

    /**
     * 校验分享链接密码。无密码时直接通过。
     */
    public void verifyPassword(FormShareLink link, String rawPassword) {
        // 没设密码就不用验，直接放行
        if (!StringUtils.hasText(link.getPasswordHash())) {
            return;
        }

        // 密码没填或者对不上，都算密码错误
        if (!StringUtils.hasText(rawPassword)
                || !passwordEncoder.matches(rawPassword, link.getPasswordHash())) {
            throw new BizException(ErrorCode.ACCESS_PASSWORD_ERROR);
        }
    }

    /**
     * 提交成功后消费一次额度。并发安全，失败时不泄露具体原因。
     */
    public void consume(Long linkId) {
        // 这个 update 带了条件，返回 0 就说明没抢到额度
        int yingXiangHangShu = linkMapper.consume(linkId);
        if (yingXiangHangShu == 0) {
            throw new BizException(ErrorCode.SHARE_LINK_INVALID);
        }
    }

    private String chaRuWeiYiToken(FormShareLink link) {
        // token 是随机的，但理论上还是可能撞，撞了就换一个再试
        // 试 5 次还不行就认了，这概率比中彩票还低
        for (int i = 0; i < 5; i++) {
            String token = shengChengToken();
            link.setTokenHash(suanSha256(token));

            try {
                linkMapper.insert(link);
                return token;
            } catch (DuplicateKeyException ex) {
                // 插入失败要把 id 清掉，不然下一次 insert 会带着旧 id 出问题
                link.setId(null);

                if (i == 4) {
                    throw new BizException(ErrorCode.INTERNAL_ERROR, "生成分享链接失败，请重试");
                }
            }
        }

        // 正常走不到这儿，编译器不知道，补一个兜底
        throw new BizException(ErrorCode.INTERNAL_ERROR, "生成分享链接失败，请重试");
    }

    private FormShareLink zhaoLianJie(Long formId, Long linkId) {
        FormShareLink lianJie = linkMapper.selectById(linkId);

        // 链接得存在，而且必须属于这个表单，防止拿别人的 linkId 来操作
        if (lianJie == null || !formId.equals(lianJie.getFormId())) {
            throw new BizException(ErrorCode.NOT_FOUND, "分享链接不存在");
        }
        return lianJie;
    }

    private void yanZhengCanShu(ShareLinkCreateRequest request, boolean creating) {
        // 创建时名称必填，更新时可以不传
        if (creating && !StringUtils.hasText(request.getName())) {
            throw new BizException(ErrorCode.PARAM_ERROR, "链接名称不能为空");
        }

        if (request.getName() != null && request.getName().length() > 128) {
            throw new BizException(ErrorCode.PARAM_ERROR, "链接名称不能超过 128 个字符");
        }

        if (request.getMaxUses() != null && request.getMaxUses() < 0) {
            throw new BizException(ErrorCode.PARAM_ERROR, "最大使用次数不能为负数");
        }

        if (request.getExpireTime() != null
                && !request.getExpireTime().isAfter(LocalDateTime.now())) {
            throw new BizException(ErrorCode.PARAM_ERROR, "有效期必须晚于当前时间");
        }

        if (request.getChannel() != null && request.getChannel().length() > 64) {
            throw new BizException(ErrorCode.PARAM_ERROR, "渠道标签不能超过 64 个字符");
        }

        if (request.getPassword() != null) {
            // 除了字符数，还得看 UTF-8 字节数，BCrypt 只认前 72 字节
            // 这个坑我踩过，中文密码看着不长，字节数早就超了
            int ziJieShu = request.getPassword().getBytes(StandardCharsets.UTF_8).length;
            if (request.getPassword().length() > 64 || ziJieShu > 72) {
                throw new BizException(ErrorCode.PARAM_ERROR, "访问密码过长");
            }
        }
    }

    private String jiaMiMiMa(String password) {
        // 空密码就返回 null，表示这个链接不设密码
        if (!StringUtils.hasText(password)) {
            return null;
        }
        return passwordEncoder.encode(password);
    }

    private String shengChengToken() {
        // 先搞一堆随机字节，再转成 URL 安全的 Base64
        // withoutPadding 是为了 URL 短一点，也省得处理等号
        byte[] suiJiZiJie = new byte[TOKEN_BYTES];
        RANDOM.nextBytes(suiJiZiJie);

        Base64.Encoder bianMaQi = Base64.getUrlEncoder().withoutPadding();
        return bianMaQi.encodeToString(suiJiZiJie);
    }

    private String suanSha256(String value) {
        // Java 自带的 MessageDigest 就够用了，没必要引第三方库
        try {
            MessageDigest zhaiYao = MessageDigest.getInstance("SHA-256");
            byte[] haXiZhi = zhaiYao.digest(value.getBytes(StandardCharsets.UTF_8));

            // 一个字节要转成两位十六进制，所以长度乘 2
            StringBuilder pinJie = new StringBuilder(haXiZhi.length * 2);

            for (byte ziJie : haXiZhi) {
                // 高四位和低四位分别转，别直接用 Integer.toHexString，会丢前导零
                int gaoSiWei = (ziJie >> 4) & 0xF;
                int diSiWei = ziJie & 0xF;
                pinJie.append(Character.forDigit(gaoSiWei, 16));
                pinJie.append(Character.forDigit(diSiWei, 16));
            }

            return pinJie.toString();
        } catch (NoSuchAlgorithmException e) {
            // SHA-256 是 JDK 必须支持的，真走到这儿说明环境有问题
            throw new IllegalStateException("SHA-256 不可用", e);
        }
    }

    private ShareLinkVO zhuanVO(FormShareLink link, String token) {
        ShareLinkVO vo = new ShareLinkVO();
        vo.setId(link.getId());
        vo.setName(link.getName());
        vo.setToken(token);

        // 只有创建的时候才有 token，其他时候 URL 给 null
        if (token == null) {
            vo.setUrl(null);
        } else {
            vo.setUrl(baseUrl + "/s/" + token);
        }

        vo.setExpireTime(link.getExpireTime());
        vo.setMaxUses(link.getMaxUses());
        vo.setUsedCount(link.getUsedCount());
        vo.setChannel(link.getChannel());
        vo.setStatus(link.getStatus());
        vo.setCreateTime(link.getCreateTime());
        return vo;
    }

    private String quKongZhuanNull(String value) {
        // 空白字符串统一转成 null，省得库里有 '' 又有 null，查起来烦
        if (StringUtils.hasText(value)) {
            return value.trim();
        }
        return null;
    }

    private void jiLuShenJi(String action, Long formId, Object detail) {
        CurrentUser dangQianYongHu = CurrentUserHolder.getOrNull();

        AuditEvent shiJian = AuditEvent.builder()
                .traceId(TraceContext.getTraceId())
                .userId(dangQianYongHu == null ? null : dangQianYongHu.getId())
                .userName(dangQianYongHu == null ? null : dangQianYongHu.getUsername())
                .action(action)
                .resourceType("FORM")
                .resourceId(String.valueOf(formId))
                .detail(detail)
                .result("SUCCESS")
                .build();

        eventPublisher.publishEvent(shiJian);
    }
}
