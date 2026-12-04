package com.hsxa.form.api.controller;

import com.hsxa.form.common.api.ApiResponse;
import com.hsxa.form.common.util.WebUtils;
import com.hsxa.form.form.entity.FormShareLink;
import com.hsxa.form.form.service.FormService;
import com.hsxa.form.form.service.ShareLinkService;
import com.hsxa.form.submission.model.AccessVO;
import com.hsxa.form.submission.model.PublicFormVO;
import com.hsxa.form.submission.model.SubmitRequest;
import com.hsxa.form.submission.model.SubmitResultVO;
import com.hsxa.form.submission.model.UniqueRequest;
import com.hsxa.form.submission.model.UniqueVO;
import com.hsxa.form.submission.service.AccessControlService;
import com.hsxa.form.submission.service.SubmissionService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/v1/public")
/**
 * PublicController —— 这部分是接口的入口，主要就是接参数、调 service、包装返回值，没太多花样。
 */
public class PublicController {

    private final SubmissionService submissionService;
    private final AccessControlService accessService;
    private final ShareLinkService shareLinkService;
    private final FormService formService;

    public PublicController(SubmissionService submissionService, AccessControlService accessService,
                            ShareLinkService shareLinkService, FormService formService) {
        this.submissionService = submissionService;
        this.accessService = accessService;
        this.shareLinkService = shareLinkService;
        this.formService = formService;
    }

    @GetMapping("/forms/{code}")
    public ApiResponse<PublicFormVO> form(@PathVariable String code,
                                          @RequestParam(required = false) String password,
                                          HttpServletRequest request) {
        return ApiResponse.ok(accessService.load(code, null, password));
    }

    @PostMapping("/forms/{code}/access")
    public ApiResponse<AccessVO> access(@PathVariable String code,
                                        @RequestBody(required = false) Map<String, Object> body,
                                        HttpServletRequest request) {
        String password = body == null ? null : String.valueOf(body.get("password"));
        return ApiResponse.ok(accessService.grant(code, password, null, WebUtils.clientIp(request)));
    }

    @GetMapping("/shares/{token}")
    public ApiResponse<PublicFormVO> share(@PathVariable String token,
                                           @RequestParam(required = false) String password) {
        FormShareLink link = shareLinkService.resolveByToken(token);
        return ApiResponse.ok(accessService.load(formCode(link), token, password));
    }

    @PostMapping("/shares/{token}/access")
    public ApiResponse<AccessVO> shareAccess(@PathVariable String token,
                                             @RequestBody(required = false) Map<String, Object> body,
                                             HttpServletRequest request) {
        FormShareLink link = shareLinkService.resolveByToken(token);
        String password = body == null ? null : String.valueOf(body.get("password"));
        shareLinkService.verifyPassword(link, password);
        return ApiResponse.ok(accessService.grant(formCode(link), null, token, WebUtils.clientIp(request)));
    }

    @PostMapping("/forms/{code}/validate-unique")
    public ApiResponse<UniqueVO> unique(@PathVariable String code,
                                        @Valid @RequestBody UniqueRequest request) {
        return ApiResponse.ok(submissionService.checkUnique(code, request));
    }

    @PostMapping("/forms/{code}/draft")
    public ApiResponse<Map<String, Object>> draft(@PathVariable String code,
                                                  @Valid @RequestBody SubmitRequest request) {
        String draftId = submissionService.saveDraft(code, request);
        return ApiResponse.ok(Map.of("draftId", draftId));
    }

    @PostMapping("/forms/{code}/submissions")
    public ApiResponse<SubmitResultVO> submit(@PathVariable String code,
                                              @Valid @RequestBody SubmitRequest request,
                                              @RequestHeader(value = "X-Share-Token", required = false) String shareToken,
                                              @RequestHeader(value = "X-Access-Token", required = false) String accessToken,
                                              @RequestHeader(value = "X-Access-Password", required = false) String password,
                                              HttpServletRequest servletRequest) {
        if (StringUtils.hasText(shareToken)) {
            request.setShareToken(shareToken);
        }
        if (StringUtils.hasText(accessToken)) {
            request.setAccessToken(accessToken);
        }
        if (StringUtils.hasText(password)) {
            request.setAccessPassword(password);
        }
        return ApiResponse.ok(submissionService.submit(code, request, WebUtils.clientIp(servletRequest),
                WebUtils.userAgent(servletRequest)));
    }

    @GetMapping("/forms/{code}/result/{submissionNo}")
    public ApiResponse<Map<String, Object>> result(@PathVariable String code,
                                                   @PathVariable String submissionNo) {
        return ApiResponse.ok(submissionService.result(code, submissionNo));
    }

    private String formCode(FormShareLink link) {
        return formService.findForm(link.getFormId()).getCode();
    }
}
