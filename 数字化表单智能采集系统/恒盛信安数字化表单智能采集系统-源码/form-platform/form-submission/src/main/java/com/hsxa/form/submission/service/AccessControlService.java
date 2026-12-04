package com.hsxa.form.submission.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.hsxa.form.common.api.ErrorCode;
import com.hsxa.form.common.exception.BizException;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.common.util.LocalCache;
import com.hsxa.form.form.entity.FormShareLink;
import com.hsxa.form.form.entity.FormTemplate;
import com.hsxa.form.form.entity.FormVersion;
import com.hsxa.form.form.service.FormService;
import com.hsxa.form.form.service.ShareLinkService;
import com.hsxa.form.security.context.CurrentUserHolder;
import com.hsxa.form.submission.entity.FormSubmission;
import com.hsxa.form.submission.mapper.FormSubmissionMapper;
import com.hsxa.form.submission.model.AccessVO;
import com.hsxa.form.submission.model.PublicFormVO;

import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;


import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * 填报访问控制：登录 / 匿名 / 密码 / 白名单 / 分享链接，外加时间窗口、名额、提交次数。
 *
 * 这块逻辑分支不少，我当时对着需求文档一条一条抄的。别看着 if 多就头大，
 * 其实每一段就管一种访问方式，从上往下顺着看就清楚了。
 */
@Service
public class AccessControlService {

    private static final String ACCESS_PREFIX = "form:access:";
    private static final String PASSWORD_FAIL_PREFIX = "form:pwd:fail:";
    private static final long ACCESS_TTL_MIAO = 30 * 60;
    private static final int MAX_PASSWORD_FAIL = 5;

    private final FormService formService;
    private final ShareLinkService shareLinkService;
    private final PasswordEncoder passwordEncoder;

    private final FormSubmissionMapper submissionMapper;

    public AccessControlService(FormService formService, ShareLinkService shareLinkService,
                                PasswordEncoder passwordEncoder,
                                FormSubmissionMapper submissionMapper) {
        this.formService = formService;
        this.shareLinkService = shareLinkService;
        this.passwordEncoder = passwordEncoder;

        this.submissionMapper = submissionMapper;
    }

    public static final class AccessResult {
        private final FormShareLink shareLink;
        private final String channel;

        public AccessResult(FormShareLink shareLink, String channel) {
            this.shareLink = shareLink;
            this.channel = channel;
        }

        public FormShareLink getShareLink() {
            return shareLink;
        }

        public String getChannel() {
            return channel;
        }
    }

    public PublicFormVO load(String code, String shareToken, String password) {
        FormTemplate biaoDan = formService.findByCode(code);

        // 表单没发布或者过了时间，后面啥都不用干
        requireOpen(biaoDan);

        AccessResult fangWenJieGuo = jiaoYanFangWen(biaoDan, shareToken, password, null, null);

        FormVersion banBen = formService.getPublishedVersion(biaoDan);

        PublicFormVO jieGuo = new PublicFormVO();
        jieGuo.setFormId(biaoDan.getId());
        jieGuo.setFormCode(biaoDan.getCode());
        jieGuo.setTitle(biaoDan.getName());
        jieGuo.setVersionId(banBen.getId());
        jieGuo.setSchema(JsonUtils.readTree(banBen.getSchemaJson()));

        // 前端的 mode 只有 SHARE / LOGIN / PASSWORD / WHITELIST 这几种，
        // 数据库里 LINK 要翻译成 SHARE，不然前端不认识
        Map<String, Object> fangWenSheZhi = new HashMap<>();
        if ("LINK".equals(biaoDan.getAccessMode())) {
            fangWenSheZhi.put("mode", "SHARE");
        } else {
            fangWenSheZhi.put("mode", biaoDan.getAccessMode());
        }
        fangWenSheZhi.put("needPassword", shiFouXuYaoMiMa(biaoDan, fangWenJieGuo.getShareLink()));
        fangWenSheZhi.put("anonymous", !"LOGIN".equals(biaoDan.getAccessMode()));
        jieGuo.setAccess(fangWenSheZhi);

        // 这两个设置先写死，等前端真提需求了再做成可配置
        Map<String, Object> sheZhi = new HashMap<>();
        sheZhi.put("allowDraft", true);
        sheZhi.put("submitText", "提交");
        jieGuo.setSettings(sheZhi);

        jieGuo.setServerTime(LocalDateTime.now());

        if (fangWenJieGuo.getShareLink() != null) {
            jieGuo.setShareChannel(fangWenJieGuo.getShareLink().getChannel());
        }

        return jieGuo;
    }

    public AccessVO grant(String code, String password, String shareToken, String ip) {
        FormTemplate biaoDan = formService.findByCode(code);
        requireOpen(biaoDan);

        // 先按正常流程验一遍密码/分享链接，验过了才发 token
        jiaoYanFangWen(biaoDan, shareToken, password, null, ip);

        String fangWenLingPai = UUID.randomUUID().toString();

        // token 里记表单 id 和 ip 的 hash，30 分钟过期
        // 存 hash 不存明文 ip，主要是缓存里不留原始 ip 明文
        LocalCache.getInstance().set(ACCESS_PREFIX + fangWenLingPai,
                biaoDan.getId() + ":" + jiSuanHaXi(ip), ACCESS_TTL_MIAO);

        return new AccessVO(fangWenLingPai, ACCESS_TTL_MIAO);
    }

    public AccessResult verifyForSubmit(FormTemplate form, String shareToken, String password,
                                        String accessToken, String ip) {
        // 提交这边就是换个名字，逻辑还是同一套
        return jiaoYanFangWen(form, shareToken, password, accessToken, ip);
    }

    /**
     * 校验提交次数与总名额。submitterKey 为 u:{userId} 或 ip:{sha256(ip)}。
     */
    public void checkLimits(FormTemplate form, String submitterKey) {
        // 名额是整张表单的总量，0 表示不限
        int mingE;
        if (form.getQuota() == null) {
            mingE = 0;
        } else {
            mingE = form.getQuota();
        }

        // 被驳回的不算占用名额，这个规则是业务那边定的
        LambdaQueryWrapper<FormSubmission> mingEChaXun = new LambdaQueryWrapper<FormSubmission>()
                .eq(FormSubmission::getFormId, form.getId())
                .eq(FormSubmission::getDeleted, 0)
                .ne(FormSubmission::getStatus, "REJECTED");
        Long yiTiJiaoShu = submissionMapper.selectCount(mingEChaXun);

        if (mingE > 0 && yiTiJiaoShu != null && yiTiJiaoShu >= mingE) {
            throw new BizException(ErrorCode.QUOTA_FULL);
        }

        // 下面是单个人的提交次数限制，0 也代表不限
        int ciShuShangXian;
        if (form.getSubmitLimit() == null) {
            ciShuShangXian = 0;
        } else {
            ciShuShangXian = form.getSubmitLimit();
        }
        if (ciShuShangXian <= 0) {
            return;
        }

        LambdaQueryWrapper<FormSubmission> ciShuChaXun = new LambdaQueryWrapper<FormSubmission>()
                .eq(FormSubmission::getFormId, form.getId())
                .eq(FormSubmission::getDeleted, 0);

        // u: 开头是登录用户，ip: 开头是匿名用户，前缀在 SubmissionService 那边拼的
        if (submitterKey.startsWith("u:")) {
            String yongHuIdWenBen = submitterKey.substring(2);
            ciShuChaXun.eq(FormSubmission::getSubmitterId, Long.parseLong(yongHuIdWenBen));
        } else {
            String ipWenBen = submitterKey.substring(3);
            ciShuChaXun.eq(FormSubmission::getSubmitterIp, ipWenBen);
        }

        String zhouQi = form.getLimitPeriod();
        LocalDateTime qiShiShiJian = null;

        if ("DAY".equals(zhouQi)) {
            // 当天零点
            qiShiShiJian = LocalDateTime.now().toLocalDate().atStartOfDay();
        } else if ("MONTH".equals(zhouQi)) {
            // 本月一号零点
            qiShiShiJian = LocalDateTime.now().toLocalDate().withDayOfMonth(1).atStartOfDay();
        }

        if (qiShiShiJian != null) {
            ciShuChaXun.ge(FormSubmission::getCreateTime, qiShiShiJian);
        }

        Long yiTiJiaoCiShu = submissionMapper.selectCount(ciShuChaXun);
        if (yiTiJiaoCiShu != null && yiTiJiaoCiShu >= ciShuShangXian) {
            throw new BizException(ErrorCode.DUPLICATE_SUBMISSION, "提交次数已达上限");
        }
    }

    private AccessResult jiaoYanFangWen(FormTemplate form, String shareToken, String password,
                                        String accessToken, String ip) {
        // 带了 accessToken 就先认 token，token 有效就不再看别的了
        if (StringUtils.hasText(accessToken)) {
            String huanCunZhi = LocalCache.getInstance().get(ACCESS_PREFIX + accessToken);

            if (huanCunZhi == null || !huanCunZhi.startsWith(form.getId() + ":")) {
                throw new BizException(ErrorCode.UNAUTHORIZED, "访问令牌无效或已过期");
            }

            // token 进来的算 LINK 渠道，虽然实际可能是密码换的，但统计上先这么归
            return new AccessResult(null, "LINK");
        }

        FormShareLink fenXiangLianJie = null;

        // 有 shareToken 或者表单本身就是 LINK 模式，就去解析分享链接
        if (StringUtils.hasText(shareToken) || "LINK".equals(form.getAccessMode())) {
            fenXiangLianJie = shareLinkService.resolveByToken(shareToken);

            // 链接必须属于当前表单，不然拿 A 表单的链接能打开 B 表单
            if (!form.getId().equals(fenXiangLianJie.getFormId())) {
                throw new BizException(ErrorCode.SHARE_LINK_INVALID);
            }

            shareLinkService.verifyPassword(fenXiangLianJie, password);
        }

        String fangWenMoShi = form.getAccessMode();

        if (fenXiangLianJie != null) {
            // 分享链接本身就是访问凭证，不再要求登录；密码已在上方单独校验。
            // 这个空分支别删，留着是为了让下面的 else if 读起来顺一点
        } else if ("LOGIN".equals(fangWenMoShi)) {
            if (CurrentUserHolder.getOrNull() == null) {
                throw new BizException(ErrorCode.UNAUTHORIZED);
            }
        } else if ("PASSWORD".equals(fangWenMoShi)) {
            jiaoYanBiaoDanMiMa(form, password, ip);
        } else if ("WHITELIST".equals(fangWenMoShi)) {
            // 本期未建设独立白名单表：要求登录身份或分享链接，二者皆无则拒绝。
            if (CurrentUserHolder.getOrNull() == null && fenXiangLianJie == null) {
                throw new BizException(ErrorCode.NOT_IN_WHITELIST);
            }
        }

        String quDao;
        if (fenXiangLianJie == null) {
            quDao = "LINK";
        } else {
            quDao = "SHARE";
        }
        return new AccessResult(fenXiangLianJie, quDao);
    }

    private void jiaoYanBiaoDanMiMa(FormTemplate form, String password, String ip) {
        String shiBaiKey = PASSWORD_FAIL_PREFIX + form.getId() + ":" + jiSuanHaXi(ip);
        String shiBaiCiShu = LocalCache.getInstance().get(shiBaiKey);

        // 先看失败次数，超了就直接拒，连密码都不验了，防止暴力破解
        if (shiBaiCiShu != null && Integer.parseInt(shiBaiCiShu) >= MAX_PASSWORD_FAIL) {
            throw new BizException(ErrorCode.RATE_LIMITED, "密码错误次数过多，请稍后再试");
        }

        boolean miMaKong = !StringUtils.hasText(password);
        boolean meiSheZhiMiMa = !StringUtils.hasText(form.getAccessPasswordHash());
        boolean miMaBuDui = false;
        if (!miMaKong && !meiSheZhiMiMa) {
            miMaBuDui = !passwordEncoder.matches(password, form.getAccessPasswordHash());
        }

        if (miMaKong || meiSheZhiMiMa || miMaBuDui) {
            int zhiQianShiBai = 0;
            if (shiBaiCiShu != null) {
                zhiQianShiBai = Integer.parseInt(shiBaiCiShu);
            }
            // 失败计数 15 分钟过期，过了就重新开始数
            LocalCache.getInstance().set(shiBaiKey, String.valueOf(zhiQianShiBai + 1), 15 * 60);
            throw new BizException(ErrorCode.ACCESS_PASSWORD_ERROR);
        }

        // 密码对了就把失败计数清掉
        LocalCache.getInstance().delete(shiBaiKey);
    }

    private boolean shiFouXuYaoMiMa(FormTemplate form, FormShareLink link) {
        // 分享链接有自己的密码就优先用链接的，没有再看表单的
        if (link != null) {
            return StringUtils.hasText(link.getPasswordHash());
        }
        return StringUtils.hasText(form.getAccessPasswordHash());
    }

    public void requireOpen(FormTemplate form) {
        if (!"PUBLISHED".equals(form.getStatus())) {
            throw new BizException(ErrorCode.FORM_CLOSED);
        }

        LocalDateTime xianZai = LocalDateTime.now();

        if (form.getStartTime() != null && xianZai.isBefore(form.getStartTime())) {
            throw new BizException(ErrorCode.FORM_CLOSED, "表单尚未开始");
        }
        if (form.getEndTime() != null && xianZai.isAfter(form.getEndTime())) {
            throw new BizException(ErrorCode.FORM_CLOSED, "表单已结束");
        }
    }

    private String jiSuanHaXi(String value) {
        if (value == null) {
            return "anonymous";
        }
        try {
            java.security.MessageDigest zhaiYao = java.security.MessageDigest.getInstance("SHA-256");
            byte[] zhaiYaoZiJie = zhaiYao.digest(value.getBytes(java.nio.charset.StandardCharsets.UTF_8));

            // 取前 32 位十六进制就够了，再长缓存 key 也难看
            String shiLiuJinZhi = java.util.HexFormat.of().formatHex(zhaiYaoZiJie);
            return shiLiuJinZhi.substring(0, 32);
        } catch (Exception ex) {
            // 理论上不会失败，真失败了也别让访问挂掉，退化成 anonymous
            return "anonymous";
        }
    }
}
