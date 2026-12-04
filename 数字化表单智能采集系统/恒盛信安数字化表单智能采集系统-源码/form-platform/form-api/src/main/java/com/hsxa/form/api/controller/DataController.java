package com.hsxa.form.api.controller;

import com.hsxa.form.common.api.ApiResponse;
import com.hsxa.form.common.util.JsonUtils;
import com.hsxa.form.data.entity.FormQueryView;
import com.hsxa.form.data.model.ExportRequest;
import com.hsxa.form.data.model.QueryRequest;
import com.hsxa.form.data.service.DataService;
import com.hsxa.form.data.service.ExportService;
import com.hsxa.form.data.service.StatsService;
import com.hsxa.form.security.annotation.RequirePermission;
import jakarta.validation.Valid;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1")
/**
 * DataController —— 这部分是接口的入口，主要就是接参数、调 service、包装返回值，没太多花样。
 */
public class DataController {

    private final DataService dataService;
    private final StatsService statsService;
    private final ExportService exportService;
    private final JdbcTemplate jdbcTemplate;

    public DataController(DataService dataService, StatsService statsService, ExportService exportService,
                          JdbcTemplate jdbcTemplate) {
        this.dataService = dataService;
        this.statsService = statsService;
        this.exportService = exportService;
        this.jdbcTemplate = jdbcTemplate;
    }

    @PostMapping("/forms/{id}/submissions/query")
    @RequirePermission("form:data:view")
    public ApiResponse<?> query(@PathVariable Long id, @RequestBody(required = false) QueryRequest request) {
        return ApiResponse.ok(dataService.query(id, request));
    }

    @GetMapping("/forms/{id}/submissions/{sid}")
    @RequirePermission("form:data:detail")
    public ApiResponse<Map<String, Object>> detail(@PathVariable Long id, @PathVariable Long sid) {
        return ApiResponse.ok(dataService.detail(id, sid));
    }

    @PutMapping("/forms/{id}/submissions/{sid}")
    @RequirePermission("form:data:update")
    public ApiResponse<Map<String, Object>> update(@PathVariable Long id, @PathVariable Long sid,
                                                   @RequestBody Map<String, Object> values) {
        return ApiResponse.ok(dataService.update(id, sid, values));
    }

    @DeleteMapping("/forms/{id}/submissions/{sid}")
    @RequirePermission("form:data:delete")
    public ApiResponse<Void> delete(@PathVariable Long id, @PathVariable Long sid) {
        dataService.delete(id, sid);
        return ApiResponse.ok();
    }

    @GetMapping("/forms/{id}/submissions/{sid}/attachments")
    @RequirePermission("form:data:detail")
    public ApiResponse<List<Map<String, Object>>> attachments(@PathVariable Long id, @PathVariable Long sid) {
        return ApiResponse.ok(dataService.attachments(id, sid));
    }

    @GetMapping("/forms/{id}/query-views")
    @RequirePermission("form:data:view")
    public ApiResponse<List<FormQueryView>> views(@PathVariable Long id) {
        return ApiResponse.ok(dataService.views(id));
    }

    @PostMapping("/forms/{id}/query-views")
    @RequirePermission("form:data:view")
    public ApiResponse<FormQueryView> saveView(@PathVariable Long id,
                                               @Valid @RequestBody FormQueryView view) {
        return ApiResponse.ok(dataService.saveView(id, view));
    }

    @DeleteMapping("/forms/{id}/query-views/{viewId}")
    public ApiResponse<Void> deleteView(@PathVariable Long id, @PathVariable Long viewId) {
        dataService.deleteView(id, viewId);
        return ApiResponse.ok();
    }

    @GetMapping("/forms/{id}/stats/overview")
    public ApiResponse<Map<String, Object>> overview(@PathVariable Long id) {
        return ApiResponse.ok(statsService.overview(id));
    }

    @GetMapping("/forms/{id}/stats/trend")
    public ApiResponse<List<Map<String, Object>>> trend(@PathVariable Long id,
                                                        @RequestParam(required = false) String startDate,
                                                        @RequestParam(required = false) String endDate,
                                                        @RequestParam(defaultValue = "day") String granularity,
                                                        @RequestParam(required = false) String channel,
                                                        @RequestParam(required = false) Long deptId) {
        return ApiResponse.ok(statsService.trend(id, startDate, endDate, granularity, channel, deptId));
    }

    @GetMapping("/forms/{id}/stats/fields")
    public ApiResponse<List<Map<String, Object>>> fields(@PathVariable Long id,
                                                         @RequestParam(required = false) String fieldKey) {
        return ApiResponse.ok(statsService.fields(id, fieldKey));
    }

    @GetMapping("/forms/{id}/stats/channels")
    public ApiResponse<List<Map<String, Object>>> channels(@PathVariable Long id) {
        return ApiResponse.ok(statsService.channels(id));
    }

    @GetMapping("/forms/{id}/stats/ai")
    public ApiResponse<Map<String, Object>> statsAi(@PathVariable Long id) {
        return ApiResponse.ok(statsService.ai(id));
    }

    @PostMapping("/forms/{id}/exports")
    @RequirePermission("form:data:export")
    public ResponseEntity<byte[]> export(@PathVariable Long id,
                                         @RequestBody(required = false) ExportRequest request) {
        byte[] bytes = exportService.export(id, request == null ? new ExportRequest() : request);
        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION,
                        "attachment; filename*=UTF-8''" + URLEncoder.encode("form-" + id + ".xlsx", StandardCharsets.UTF_8))
                .contentType(MediaType.APPLICATION_OCTET_STREAM)
                .body(bytes);
    }

    @GetMapping("/forms/{id}/exports")
    @RequirePermission("form:data:export")
    public ApiResponse<List<Map<String, Object>>> exports(@PathVariable Long id) {
        return ApiResponse.ok(jdbcTemplate.queryForList(
                "SELECT id, task_no AS taskNo, status, progress, row_count AS rowCount, file_size AS fileSize, "
                        + "create_time AS createTime, finish_time AS finishTime FROM form_export_task "
                        + "WHERE form_id = ? ORDER BY create_time DESC LIMIT 50", id));
    }

    @GetMapping("/exports/{taskId}")
    public ApiResponse<Map<String, Object>> task(@PathVariable Long taskId) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT id, task_no AS taskNo, status, progress, row_count AS rowCount, expire_time AS expireTime "
                        + "FROM form_export_task WHERE id = ?", taskId);
        return ApiResponse.ok(rows.isEmpty() ? Map.of() : rows.get(0));
    }

    @GetMapping("/exports/{taskId}/download")
    public ResponseEntity<ByteArrayResource> download(@PathVariable Long taskId) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT form_id, query_json, fields_json FROM form_export_task WHERE id = ? AND status = 'SUCCESS'", taskId);
        if (rows.isEmpty()) {
            return ResponseEntity.notFound().build();
        }
        Map<String, Object> row = rows.get(0);
        ExportRequest request = new ExportRequest();
        Object query = row.get("query_json");
        if (query != null) {
            request.setQuery(JsonUtils.fromJson(String.valueOf(query), QueryRequest.class));
        }
        Object fields = row.get("fields_json");
        if (fields != null) {
            request.setFields(JsonUtils.fromJson(String.valueOf(fields), List.class));
        }
        byte[] bytes = exportService.export(((Number) row.get("form_id")).longValue(), request);
        return ResponseEntity.ok()
                .header(HttpHeaders.CONTENT_DISPOSITION,
                        "attachment; filename*=UTF-8''" + URLEncoder.encode("export-" + taskId + ".xlsx", StandardCharsets.UTF_8))
                .contentType(MediaType.APPLICATION_OCTET_STREAM)
                .body(new ByteArrayResource(bytes));
    }

    @PostMapping("/exports/{taskId}/cancel")
    public ApiResponse<Void> cancel(@PathVariable Long taskId) {
        jdbcTemplate.update("UPDATE form_export_task SET status='CANCELED' WHERE id=? AND status IN ('PENDING','RUNNING')", taskId);
        return ApiResponse.ok();
    }
}
