-- =====================================================================
-- Flyway V2：开发环境种子数据
-- 默认账号（首次登录后请立即修改密码）：
--   admin/admin123（超级管理员） formadmin/form123（表单管理员）
--   auditor/audit123（审核员）   reporter/user123（填报用户）
-- =====================================================================

INSERT INTO sys_dept (id, parent_id, name, code, path, level, sort_no, status) VALUES
(1, 0, '恒盛信安', 'HSXA', '/1/', 1, 1, 1),
(2, 1, '安全管理部', 'SECURITY', '/1/2/', 2, 1, 1),
(3, 1, '技术部', 'TECH', '/1/3/', 2, 2, 1),
(4, 1, '综合管理部', 'ADMIN', '/1/4/', 2, 3, 1);

INSERT INTO sys_user (id, username, password_hash, real_name, email, dept_id, status, pwd_updated_at) VALUES
(1, 'admin', '$2a$10$QPqhrWk.GTMndYi.ZF4qF.6xNeCaqs6L2OFFU6Gb1kuGr3rV9BETe', '系统管理员', 'admin@hsxa.local', 1, 1, datetime('now','localtime')),
(2, 'formadmin', '$2a$10$gM49D5/Jl6JfNVjrK6WVI.u7szIeoedpSOYi2AmN.I5XO//52zvC2', '表单管理员', 'formadmin@hsxa.local', 2, 1, datetime('now','localtime')),
(3, 'auditor', '$2a$10$QaMPVmedUP34KXSHzCtyM.2AvNkrgjH4xJdWkVrtg68EW.ls3DSiW', '安全审核员', 'auditor@hsxa.local', 2, 1, datetime('now','localtime')),
(4, 'reporter', '$2a$10$nAMMC6ClvOPP0yob.FmfZ.M.9s7ZGc0AeWZHkY5jkGrGZ5hATetDe', '填报用户', 'reporter@hsxa.local', 3, 1, datetime('now','localtime'));

INSERT INTO sys_role (id, name, code, description, builtin, status) VALUES
(1, '超级管理员', 'SUPER_ADMIN', '全部权限，不可删除', 1, 1),
(2, '表单管理员', 'FORM_ADMIN', '表单设计、发布、数据查看与导出、AI 复核', 1, 1),
(3, '部门管理员', 'DEPT_ADMIN', '本部门及下级表单与数据的管理权限', 1, 1),
(4, '审核员', 'AUDITOR', '数据查看、AI 异常复核', 1, 1),
(5, '填报用户', 'REPORTER', '查看可填报表单、提交、查看本人记录', 1, 1),
(6, '审计员', 'AUDIT_VIEWER', '审计日志只读', 1, 1);

INSERT INTO sys_user_role (user_id, role_id) VALUES
(1, 1), (2, 2), (3, 4), (4, 5);

INSERT INTO sys_role_permission (role_id, permission) VALUES
(1, '*'),
(2, 'form:template:view'), (2, 'form:template:create'), (2, 'form:template:edit'),
(2, 'form:template:delete'), (2, 'form:template:publish'), (2, 'form:template:version'),
(2, 'form:permission:manage'), (2, 'form:data:view'), (2, 'form:data:detail'),
(2, 'form:data:export'), (2, 'form:data:update'), (2, 'form:data:delete'),
(2, 'form:stats:view'), (2, 'form:ai:review'), (2, 'form:ai:config'),
(3, 'form:template:view'), (3, 'form:template:create'), (3, 'form:template:edit'),
(3, 'form:template:publish'), (3, 'form:permission:manage'), (3, 'form:data:view'),
(3, 'form:data:detail'), (3, 'form:data:export'), (3, 'form:stats:view'),
(4, 'form:template:view'), (4, 'form:data:view'), (4, 'form:data:detail'),
(4, 'form:stats:view'), (4, 'form:ai:review'),
(5, 'form:template:view'),
(6, 'system:audit:view');

INSERT INTO sys_config (config_key, config_value, value_type, description) VALUES
('security.login.max-fail', '5', 'NUMBER', '登录失败锁定阈值'),
('security.login.lock-minutes', '15', 'NUMBER', '登录失败锁定时长（分钟）'),
('form.schema.max-size', '1048576', 'NUMBER', 'FormSchema 最大字节数'),
('ai.enabled', 'false', 'BOOLEAN', 'AI 检测总开关'),
('ai.sample-rate', '0.3', 'NUMBER', 'AI 抽样检测比例'),
('export.expire-days', '7', 'NUMBER', '导出文件保留天数');

-- 示例表单 1：信息安全自查表（登录访问，已发布）
INSERT INTO form_template
(id, code, name, description, status, current_version_id, access_mode, submit_limit, limit_period,
 quota, ai_enabled, ai_policy, owner_id, dept_id, published_time, create_by)
VALUES
(1, 'SEC_INSPECT_2026', '信息安全自查表', '请于每月 25 日前完成填报，风险等级为中/高时须说明整改情况。',
 'PUBLISHED', 1, 'LOGIN', 0, 'TOTAL', 0, 1, 'MONITOR', 1, 2, datetime('now','localtime'), 1);

INSERT INTO form_version
(id, form_id, version_no, schema_json, field_count, change_log, status, published_by, published_time, create_by)
VALUES
(1, 1, 1, '{
  "schemaVersion": "1.0",
  "formId": 1,
  "formCode": "SEC_INSPECT_2026",
  "title": "信息安全自查表",
  "description": "请于每月 25 日前完成填报，风险等级为中/高时须说明整改情况。",
  "layout": {"labelWidth": 120, "labelPosition": "right", "columns": 2},
  "settings": {
    "submitText": "提交自查结果",
    "showProgress": true,
    "allowDraft": true,
    "allowAnonymous": false,
    "messageAfterSubmit": "提交成功，感谢配合"
  },
  "fields": [
    {
      "id": "f_name", "key": "reporterName", "type": "input", "label": "填报人姓名",
      "placeholder": "请输入真实姓名", "required": true, "width": 12,
      "props": {"maxLength": 30},
      "validators": [
        {"id": "r_name_1", "type": "required", "message": "请输入填报人姓名", "trigger": ["blur", "submit"], "severity": "error"},
        {"id": "r_name_2", "type": "length", "min": 2, "max": 30, "message": "姓名长度为 2~30 个字符", "trigger": ["blur", "submit"], "severity": "error"}
      ]
    },
    {
      "id": "f_phone", "key": "phone", "type": "input", "label": "联系电话",
      "placeholder": "请输入 11 位手机号", "required": true, "width": 12,
      "props": {"maxLength": 11},
      "validators": [
        {"id": "r_phone_1", "type": "phone", "message": "请输入正确的手机号", "trigger": ["blur", "submit"], "severity": "error"},
        {"id": "r_phone_2", "type": "unique", "scope": "form", "message": "该手机号已提交过", "trigger": ["submit"], "severity": "error"}
      ],
      "ai": {"enabled": true, "semantic": "phone", "sensitive": true}
    },
    {
      "id": "f_dept", "key": "department", "type": "deptPicker", "label": "所属部门",
      "required": true, "width": 12,
      "validators": [
        {"id": "r_dept_1", "type": "required", "message": "请选择所属部门", "trigger": ["change", "submit"], "severity": "error"}
      ]
    },
    {
      "id": "f_date", "key": "checkDate", "type": "date", "label": "自查日期",
      "required": true, "width": 12,
      "props": {"format": "YYYY-MM-DD", "maxDate": "today"},
      "validators": [
        {"id": "r_date_1", "type": "required", "message": "请选择自查日期", "trigger": ["change", "submit"], "severity": "error"}
      ]
    },
    {
      "id": "f_risk", "key": "riskLevel", "type": "radio", "label": "风险等级",
      "required": true, "width": 12,
      "props": {"options": [
        {"label": "低", "value": "LOW"},
        {"label": "中", "value": "MEDIUM"},
        {"label": "高", "value": "HIGH"}
      ]},
      "validators": [
        {"id": "r_risk_1", "type": "required", "message": "请选择风险等级", "trigger": ["change", "submit"], "severity": "error"}
      ]
    },
    {
      "id": "f_score", "key": "riskScore", "type": "formula", "label": "风险评分",
      "width": 12, "formula": "riskLevel == ''HIGH'' ? 3 : (riskLevel == ''MEDIUM'' ? 2 : 1)",
      "props": {"precision": 0},
      "validators": []
    },
    {
      "id": "f_desc", "key": "riskDesc", "type": "textarea", "label": "风险描述",
      "width": 24, "props": {"rows": 4, "maxLength": 500, "showCount": true},
      "validators": [
        {"id": "r_desc_1", "type": "required", "condition": {"field": "riskLevel", "operator": "in", "value": ["MEDIUM", "HIGH"]}, "message": "风险等级为中/高时必须填写风险描述", "trigger": ["blur", "submit"], "severity": "error"},
        {"id": "r_desc_2", "type": "length", "min": 10, "max": 500, "message": "风险描述为 10~500 个字符", "trigger": ["blur", "submit"], "severity": "error"}
      ],
      "ai": {"enabled": true, "semantic": "risk_description", "crossField": ["riskLevel"]}
    },
    {
      "id": "f_satisfaction", "key": "satisfaction", "type": "rate", "label": "整改满意度",
      "width": 12, "props": {"max": 5}, "validators": []
    },
    {
      "id": "f_files", "key": "evidence", "type": "upload", "label": "佐证材料",
      "width": 24, "props": {"accept": ".pdf,.doc,.docx,.png,.jpg", "maxSizeMb": 10, "maxCount": 3},
      "validators": []
    }
  ]
}', 9, '初始发布版本', 'PUBLISHED', 1, datetime('now','localtime'), 1);

INSERT INTO form_permission (form_id, principal_type, principal_id, permissions, include_child, create_by) VALUES
(1, 'ROLE', 5, '["form:view"]', 1, 1),
(1, 'ROLE', 4, '["form:view", "form:data:view", "form:data:detail", "form:ai:review"]', 1, 1),
(1, 'ROLE', 3, '["form:view", "form:data:view", "form:data:detail"]', 1, 1);

-- 示例表单 2：安全培训满意度调查（匿名访问，已发布）
INSERT INTO form_template
(id, code, name, description, status, current_version_id, access_mode, submit_limit, limit_period,
 quota, ai_enabled, ai_policy, owner_id, dept_id, published_time, create_by)
VALUES
(2, 'SATISFACTION_2026', '安全培训满意度调查', '感谢参与本次安全培训，请留下您的真实反馈。',
 'PUBLISHED', 2, 'ANONYMOUS', 1, 'TOTAL', 0, 0, 'MONITOR', 1, 4, datetime('now','localtime'), 1);

INSERT INTO form_version
(id, form_id, version_no, schema_json, field_count, change_log, status, published_by, published_time, create_by)
VALUES
(2, 2, 1, '{
  "schemaVersion": "1.0",
  "formId": 2,
  "formCode": "SATISFACTION_2026",
  "title": "安全培训满意度调查",
  "description": "感谢参与本次安全培训，请留下您的真实反馈。",
  "layout": {"labelWidth": 120, "labelPosition": "right", "columns": 1},
  "settings": {
    "submitText": "提交反馈",
    "showProgress": true,
    "allowDraft": true,
    "allowAnonymous": true,
    "messageAfterSubmit": "感谢您的反馈"
  },
  "fields": [
    {
      "id": "s_score", "key": "score", "type": "rate", "label": "总体满意度",
      "required": true, "width": 24, "props": {"max": 5},
      "validators": [
        {"id": "sr_1", "type": "required", "message": "请选择总体满意度", "trigger": ["change", "submit"], "severity": "error"}
      ]
    },
    {
      "id": "s_channel", "key": "channel", "type": "radio", "label": "了解渠道",
      "width": 24, "props": {"options": [
        {"label": "公司通知", "value": "NOTICE"},
        {"label": "同事介绍", "value": "COLLEAGUE"},
        {"label": "其他", "value": "OTHER"}
      ]}, "validators": []
    },
    {
      "id": "s_comment", "key": "comment", "type": "textarea", "label": "意见与建议",
      "width": 24, "props": {"rows": 4, "maxLength": 500, "showCount": true},
      "validators": [
        {"id": "sr_2", "type": "length", "min": 0, "max": 500, "message": "意见与建议不超过 500 个字符", "trigger": ["blur", "submit"], "severity": "error"}
      ]
    }
  ]
}', 3, '初始发布版本', 'PUBLISHED', 1, datetime('now','localtime'), 1);
