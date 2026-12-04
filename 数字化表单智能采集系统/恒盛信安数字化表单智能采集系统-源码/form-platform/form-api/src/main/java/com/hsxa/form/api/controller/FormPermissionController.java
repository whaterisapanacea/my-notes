package com.hsxa.form.api.controller;

import com.hsxa.form.common.api.ApiResponse;
import com.hsxa.form.form.model.FormPermissionSaveRequest;
import com.hsxa.form.form.model.FormPermissionVO;
import com.hsxa.form.form.model.ShareLinkCreateRequest;
import com.hsxa.form.form.model.ShareLinkVO;
import com.hsxa.form.form.service.FormPermissionService;
import com.hsxa.form.form.service.ShareLinkService;
import com.hsxa.form.security.annotation.RequirePermission;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/forms/{formId}")
/**
 * FormPermissionController —— 对外暴露的 HTTP 接口。路径那一串别随便改，改了前端全得跟着动，我上次改完忘了一处，排查了半天。
 */
public class FormPermissionController {

    private final FormPermissionService permissionService;
    private final ShareLinkService shareLinkService;

    public FormPermissionController(FormPermissionService permissionService, ShareLinkService shareLinkService) {
        this.permissionService = permissionService;
        this.shareLinkService = shareLinkService;
    }

    @GetMapping("/permissions")
    @RequirePermission("form:permission:manage")
    public ApiResponse<List<FormPermissionVO>> permissions(@PathVariable Long formId) {
        return ApiResponse.ok(permissionService.list(formId));
    }

    @PutMapping("/permissions")
    @RequirePermission("form:permission:manage")
    public ApiResponse<List<FormPermissionVO>> savePermissions(
            @PathVariable Long formId, @Valid @RequestBody FormPermissionSaveRequest request) {
        return ApiResponse.ok(permissionService.save(formId, request));
    }

    @GetMapping("/share-links")
    @RequirePermission("form:permission:manage")
    public ApiResponse<List<ShareLinkVO>> links(@PathVariable Long formId) {
        return ApiResponse.ok(shareLinkService.list(formId));
    }

    @PostMapping("/share-links")
    @RequirePermission("form:permission:manage")
    public ApiResponse<ShareLinkVO> createLink(@PathVariable Long formId,
                                               @Valid @RequestBody ShareLinkCreateRequest request) {
        return ApiResponse.ok(shareLinkService.create(formId, request));
    }

    @PutMapping("/share-links/{linkId}")
    @RequirePermission("form:permission:manage")
    public ApiResponse<ShareLinkVO> updateLink(@PathVariable Long formId, @PathVariable Long linkId,
                                               @Valid @RequestBody ShareLinkCreateRequest request) {
        return ApiResponse.ok(shareLinkService.update(formId, linkId, request));
    }

    @DeleteMapping("/share-links/{linkId}")
    @RequirePermission("form:permission:manage")
    public ApiResponse<Void> deleteLink(@PathVariable Long formId, @PathVariable Long linkId) {
        shareLinkService.delete(formId, linkId);
        return ApiResponse.ok();
    }
}
