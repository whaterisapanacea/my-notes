package com.hsxa.form.api.controller;

import com.hsxa.form.common.api.ApiResponse;
import com.hsxa.form.form.model.FormCreateRequest;
import com.hsxa.form.form.model.FormDetailVO;
import com.hsxa.form.form.model.FormSchemaVO;
import com.hsxa.form.form.model.FormUpdateRequest;
import com.hsxa.form.form.model.PublishRequest;
import com.hsxa.form.form.model.SaveSchemaRequest;
import com.hsxa.form.form.service.FormService;
import com.hsxa.form.security.annotation.RequirePermission;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/v1/forms")
/**
 * FormController —— 对外暴露的 HTTP 接口。路径那一串别随便改，改了前端全得跟着动，我上次改完忘了一处，排查了半天。
 */
public class FormController {

    private final FormService formService;

    public FormController(FormService formService) {
        this.formService = formService;
    }

    @GetMapping
    @RequirePermission("form:template:view")
    public ApiResponse<?> list(@RequestParam(defaultValue = "1") int page,
                               @RequestParam(defaultValue = "20") int size,
                               @RequestParam(required = false) String keyword,
                               @RequestParam(required = false) String status) {
        return ApiResponse.ok(formService.list(page, size, keyword, status));
    }

    @PostMapping
    @RequirePermission("form:template:create")
    public ApiResponse<FormDetailVO> create(@Valid @RequestBody FormCreateRequest request) {
        return ApiResponse.ok(formService.create(request));
    }

    @GetMapping("/{id}")
    public ApiResponse<FormDetailVO> detail(@PathVariable Long id) {
        return ApiResponse.ok(formService.detail(id));
    }

    @PutMapping("/{id}")
    public ApiResponse<FormDetailVO> update(@PathVariable Long id,
                                            @Valid @RequestBody FormUpdateRequest request) {
        return ApiResponse.ok(formService.update(id, request));
    }

    @DeleteMapping("/{id}")
    @RequirePermission("form:template:delete")
    public ApiResponse<Void> delete(@PathVariable Long id) {
        formService.delete(id);
        return ApiResponse.ok();
    }

    @PostMapping("/{id}/duplicate")
    @RequirePermission("form:template:create")
    public ApiResponse<FormDetailVO> duplicate(@PathVariable Long id) {
        return ApiResponse.ok(formService.duplicate(id));
    }

    @GetMapping("/{id}/schema")
    public ApiResponse<FormSchemaVO> schema(@PathVariable Long id) {
        return ApiResponse.ok(formService.getSchema(id));
    }

    @PutMapping("/{id}/schema")
    public ApiResponse<Map<String, Object>> saveSchema(@PathVariable Long id,
                                                       @Valid @RequestBody SaveSchemaRequest request) {
        return ApiResponse.ok(formService.saveSchema(id, request));
    }

    @PostMapping("/{id}/validate")
    public ApiResponse<Map<String, Object>> validate(@PathVariable Long id) {
        return ApiResponse.ok(formService.validatePublish(id));
    }

    @PostMapping("/{id}/publish")
    public ApiResponse<Map<String, Object>> publish(@PathVariable Long id,
                                                    @RequestBody(required = false) PublishRequest request) {
        return ApiResponse.ok(formService.publish(id, request == null ? new PublishRequest() : request));
    }

    @PostMapping("/{id}/pause")
    public ApiResponse<Void> pause(@PathVariable Long id) {
        formService.pause(id);
        return ApiResponse.ok();
    }

    @PostMapping("/{id}/resume")
    public ApiResponse<Void> resume(@PathVariable Long id) {
        formService.resume(id);
        return ApiResponse.ok();
    }

    @PostMapping("/{id}/archive")
    public ApiResponse<Void> archive(@PathVariable Long id) {
        formService.archive(id);
        return ApiResponse.ok();
    }

    @GetMapping("/{id}/versions")
    @RequirePermission("form:template:version")
    public ApiResponse<?> versions(@PathVariable Long id) {
        return ApiResponse.ok(formService.versions(id));
    }

    @GetMapping("/{id}/versions/{versionId}")
    @RequirePermission("form:template:version")
    public ApiResponse<Map<String, Object>> versionDetail(@PathVariable Long id, @PathVariable Long versionId) {
        return ApiResponse.ok(formService.versionDetail(id, versionId));
    }

    @GetMapping("/{id}/versions/diff")
    @RequirePermission("form:template:version")
    public ApiResponse<Map<String, Object>> diff(@PathVariable Long id,
                                                 @RequestParam(required = false) Long fromVersionId,
                                                 @RequestParam(required = false) Long toVersionId) {
        return ApiResponse.ok(formService.diff(id, fromVersionId, toVersionId));
    }

    @PostMapping("/{id}/versions/{versionId}/rollback")
    @RequirePermission("form:template:version")
    public ApiResponse<Map<String, Object>> rollback(@PathVariable Long id, @PathVariable Long versionId) {
        return ApiResponse.ok(formService.rollback(id, versionId));
    }
}
