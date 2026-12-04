package com.hsxa.form.submission.model;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Data
/**
 * SubmitRequest —— 传参用的 DTO，字段含义看名字基本能猜出来。校验啥的不在这儿做，交给上游去管。
 */
public class SubmitRequest {

    @NotBlank(message = "幂等令牌不能为空")
    private String clientToken;

    private Long formVersionId;

    private Map<String, Object> values = new HashMap<>();

    private Map<String, Object> subforms = new HashMap<>();

    private List<AttachmentRef> attachments = new ArrayList<>();

    private SubmitMeta meta = new SubmitMeta();

    /** 分享链接原始 token，由 X-Share-Token 请求头注入。 */
    private String shareToken;

    /** 一次性访问令牌，由 X-Access-Token 请求头注入。 */
    private String accessToken;

    /** 访问密码，由 X-Access-Password 请求头注入。 */
    private String accessPassword;
}
