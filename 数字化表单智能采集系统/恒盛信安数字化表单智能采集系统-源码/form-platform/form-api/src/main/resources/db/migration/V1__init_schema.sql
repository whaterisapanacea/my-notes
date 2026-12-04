-- =====================================================================
-- 恒盛信安数字化表单智能采集系统 V1.0
-- Flyway V1：初始化 19 张业务表（严格依据 docs/07-数据库设计.md）
-- 约定：BIGINT 自增主键、TEXT、逻辑删除、不建物理外键
-- =====================================================================

-- ------------------------- 组织与权限 -------------------------
CREATE TABLE sys_dept (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  parent_id     BIGINT NOT NULL DEFAULT 0,
  name          VARCHAR(64)  NOT NULL,
  code          VARCHAR(64)  NOT NULL,
  path          VARCHAR(512) NOT NULL DEFAULT '',
  level         INTEGER NOT NULL DEFAULT 1,
  sort_no       INT NOT NULL DEFAULT 0,
  leader_id     BIGINT NULL,
  status        TINYINT NOT NULL DEFAULT 1,
  deleted       TINYINT NOT NULL DEFAULT 0,
  create_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (code)
);
CREATE INDEX sys_dept_idx_parent ON sys_dept(parent_id);
CREATE INDEX sys_dept_idx_path ON sys_dept(path);
CREATE TABLE sys_user (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username      VARCHAR(64)  NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  real_name     VARCHAR(64)  NOT NULL,
  phone         VARCHAR(255) NULL,
  phone_hash    CHAR(64) NULL,
  email         VARCHAR(128) NULL,
  dept_id       BIGINT NOT NULL,
  avatar        VARCHAR(512) NULL,
  status        TINYINT NOT NULL DEFAULT 1,
  last_login_at TIMESTAMP NULL,
  last_login_ip VARCHAR(64) NULL,
  pwd_updated_at TIMESTAMP NULL,
  deleted       TINYINT NOT NULL DEFAULT 0,
  create_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (username)
);
CREATE INDEX sys_user_idx_dept ON sys_user(dept_id);
CREATE INDEX sys_user_idx_phone_hash ON sys_user(phone_hash);
CREATE TABLE sys_role (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name        VARCHAR(64) NOT NULL,
  code        VARCHAR(64) NOT NULL,
  description VARCHAR(255) NULL,
  builtin     TINYINT NOT NULL DEFAULT 0,
  status      TINYINT NOT NULL DEFAULT 1,
  deleted     TINYINT NOT NULL DEFAULT 0,
  create_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (code)
);
CREATE TABLE sys_user_role (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id BIGINT NOT NULL,
  role_id BIGINT NOT NULL,
  UNIQUE (user_id, role_id)
);
CREATE INDEX sys_user_role_idx_role ON sys_user_role(role_id);
CREATE TABLE sys_role_permission (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  role_id    BIGINT NOT NULL,
  permission VARCHAR(128) NOT NULL,
  UNIQUE (role_id, permission)
);
-- ------------------------- 表单与版本 -------------------------
CREATE TABLE form_template (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code              VARCHAR(32)  NOT NULL,
  name              VARCHAR(128) NOT NULL,
  description       VARCHAR(512) NULL,
  category_id       BIGINT NULL,
  status            VARCHAR(16) NOT NULL DEFAULT 'DRAFT',
  current_version_id BIGINT NULL,
  access_mode       VARCHAR(16) NOT NULL DEFAULT 'LOGIN',
  access_password_hash VARCHAR(255) NULL,
  submit_limit      INT NOT NULL DEFAULT 1,
  limit_period      VARCHAR(16) NOT NULL DEFAULT 'TOTAL',
  start_time        TIMESTAMP NULL,
  end_time          TIMESTAMP NULL,
  quota             INT NOT NULL DEFAULT 0,
  ai_enabled        TINYINT NOT NULL DEFAULT 0,
  ai_policy         VARCHAR(16) NOT NULL DEFAULT 'MONITOR',
  owner_id          BIGINT NOT NULL,
  dept_id           BIGINT NOT NULL,
  published_time    TIMESTAMP NULL,
  deleted           TINYINT NOT NULL DEFAULT 0,
  create_by         BIGINT NOT NULL,
  create_time       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (code)
);
CREATE INDEX form_template_idx_status ON form_template(status);
CREATE INDEX form_template_idx_owner ON form_template(owner_id);
CREATE INDEX form_template_idx_dept ON form_template(dept_id);
CREATE TABLE form_version (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  form_id       BIGINT NOT NULL,
  version_no    INT NOT NULL,
  schema_json   TEXT NOT NULL,
  field_count   INT NOT NULL DEFAULT 0,
  change_log    VARCHAR(1024) NULL,
  status        VARCHAR(16) NOT NULL DEFAULT 'DRAFT',
  published_by  BIGINT NULL,
  published_time TIMESTAMP NULL,
  create_by     BIGINT NOT NULL,
  create_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (form_id, version_no)
);
CREATE INDEX form_version_idx_form_status ON form_version(form_id, status);
CREATE TABLE form_permission (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  form_id        BIGINT NOT NULL,
  principal_type VARCHAR(16) NOT NULL,
  principal_id   BIGINT NOT NULL,
  permissions    TEXT NOT NULL,
  include_child  TINYINT NOT NULL DEFAULT 1,
  expire_time    TIMESTAMP NULL,
  create_by      BIGINT NOT NULL,
  create_time    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (form_id, principal_type, principal_id)
);
CREATE INDEX form_permission_idx_principal ON form_permission(principal_type, principal_id);
CREATE TABLE form_share_link (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  form_id       BIGINT NOT NULL,
  name          VARCHAR(128) NOT NULL,
  token_hash    CHAR(64) NOT NULL,
  password_hash VARCHAR(255) NULL,
  expire_time   TIMESTAMP NULL,
  max_uses      INT NOT NULL DEFAULT 0,
  used_count    INT NOT NULL DEFAULT 0,
  channel       VARCHAR(64) NULL,
  status        TINYINT NOT NULL DEFAULT 1,
  create_by     BIGINT NOT NULL,
  create_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (token_hash)
);
CREATE INDEX form_share_link_idx_form ON form_share_link(form_id);
CREATE TABLE form_query_view (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  form_id     BIGINT NOT NULL,
  name        VARCHAR(64) NOT NULL,
  query_json  TEXT NOT NULL,
  shared      TINYINT NOT NULL DEFAULT 0,
  owner_id    BIGINT NOT NULL,
  create_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX form_query_view_idx_form_owner ON form_query_view(form_id, owner_id);
-- ------------------------- 提交数据 -------------------------
CREATE TABLE form_submission (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  form_id          BIGINT NOT NULL,
  form_version_id  BIGINT NOT NULL,
  submission_no    VARCHAR(48) NOT NULL,
  data_json        TEXT NOT NULL,
  submitter_id     BIGINT NULL,
  submitter_name   VARCHAR(64) NULL,
  submitter_dept_id BIGINT NULL,
  submitter_phone_hash CHAR(64) NULL,
  submitter_ip     VARCHAR(64) NULL,
  user_agent       VARCHAR(512) NULL,
  device_id        VARCHAR(128) NULL,
  channel          VARCHAR(32) NOT NULL DEFAULT 'LINK',
  duration_ms      INT NULL,
  status           VARCHAR(16) NOT NULL DEFAULT 'NORMAL',
  ai_score         DECIMAL(5,4) NULL,
  ai_level         VARCHAR(8) NULL,
  ai_status        VARCHAR(16) NOT NULL DEFAULT 'PENDING',
  review_status    VARCHAR(16) NOT NULL DEFAULT 'NONE',
  client_token     CHAR(36) NOT NULL,
  source           VARCHAR(32) NULL,
  deleted          TINYINT NOT NULL DEFAULT 0,
  create_time      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (submission_no),
  UNIQUE (form_id, client_token)
);
CREATE INDEX form_submission_idx_form_time ON form_submission(form_id, create_time);
CREATE INDEX form_submission_idx_form_status ON form_submission(form_id, status);
CREATE INDEX form_submission_idx_form_ai ON form_submission(form_id, ai_level, review_status);
CREATE INDEX form_submission_idx_submitter ON form_submission(submitter_id, create_time);
CREATE INDEX form_submission_idx_dept ON form_submission(submitter_dept_id, create_time);
CREATE TABLE form_submission_value (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  submission_id BIGINT NOT NULL,
  form_id       BIGINT NOT NULL,
  field_key     VARCHAR(64) NOT NULL,
  value_text    VARCHAR(1024) NULL,
  value_num     DECIMAL(24,6) NULL,
  value_date    TIMESTAMP NULL,
  value_json    TEXT NULL,
  UNIQUE (submission_id, field_key)
);
CREATE INDEX form_submission_value_idx_text ON form_submission_value(form_id, field_key, value_text);
CREATE INDEX form_submission_value_idx_num ON form_submission_value(form_id, field_key, value_num);
CREATE INDEX form_submission_value_idx_date ON form_submission_value(form_id, field_key, value_date);
CREATE TABLE form_attachment (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  form_id       BIGINT NOT NULL,
  submission_id BIGINT NULL,
  field_key     VARCHAR(64) NULL,
  file_name     VARCHAR(255) NOT NULL,
  file_key      VARCHAR(512) NOT NULL,
  file_size     BIGINT NOT NULL,
  content_type  VARCHAR(128) NULL,
  sha256        CHAR(64) NULL,
  status        VARCHAR(16) NOT NULL DEFAULT 'TEMP',
  create_by     BIGINT NULL,
  create_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX form_attachment_idx_submission ON form_attachment(submission_id);
CREATE INDEX form_attachment_idx_temp ON form_attachment(status, create_time);
CREATE TABLE form_export_task (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_no      VARCHAR(40) NOT NULL,
  form_id      BIGINT NOT NULL,
  export_type  VARCHAR(8) NOT NULL,
  query_json   TEXT NULL,
  fields_json  TEXT NOT NULL,
  row_count    INT NULL,
  status       VARCHAR(16) NOT NULL DEFAULT 'PENDING',
  progress     INTEGER NOT NULL DEFAULT 0,
  file_key     VARCHAR(512) NULL,
  file_size    BIGINT NULL,
  masked       TINYINT NOT NULL DEFAULT 1,
  error_msg    VARCHAR(512) NULL,
  expire_time  TIMESTAMP NULL,
  created_by   BIGINT NOT NULL,
  create_time  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  finish_time  TIMESTAMP NULL,
  UNIQUE (task_no)
);
CREATE INDEX form_export_task_idx_form_creator ON form_export_task(form_id, created_by, create_time);
CREATE TABLE form_stats_daily (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  form_id        BIGINT NOT NULL,
  stat_date      DATE NOT NULL,
  pv             INT NOT NULL DEFAULT 0,
  uv             INT NOT NULL DEFAULT 0,
  start_count    INT NOT NULL DEFAULT 0,
  submit_count   INT NOT NULL DEFAULT 0,
  valid_count    INT NOT NULL DEFAULT 0,
  abnormal_count INT NOT NULL DEFAULT 0,
  review_count   INT NOT NULL DEFAULT 0,
  avg_duration_ms INT NULL,
  channel_json   TEXT NULL,
  create_time    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (form_id, stat_date)
);
CREATE INDEX form_stats_daily_idx_date ON form_stats_daily(stat_date);
-- ------------------------- AI 与审计 -------------------------
CREATE TABLE ai_check_result (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  submission_id BIGINT NOT NULL,
  form_id       BIGINT NOT NULL,
  status        VARCHAR(16) NOT NULL DEFAULT 'PENDING',
  score         DECIMAL(5,4) NULL,
  level         VARCHAR(8) NULL,
  categories    TEXT NULL,
  reasons       TEXT NULL,
  signals       TEXT NULL,
  model         VARCHAR(64) NULL,
  prompt_version VARCHAR(32) NULL,
  latency_ms    INT NULL,
  token_usage   INT NULL,
  error_msg     VARCHAR(512) NULL,
  review_status VARCHAR(16) NOT NULL DEFAULT 'PENDING',
  create_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  update_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (submission_id)
);
CREATE INDEX ai_check_result_idx_form_level ON ai_check_result(form_id, level, review_status);
CREATE INDEX ai_check_result_idx_form_status ON ai_check_result(form_id, status);
CREATE TABLE ai_review_record (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  check_id      BIGINT NOT NULL,
  submission_id BIGINT NOT NULL,
  form_id       BIGINT NOT NULL,
  result        VARCHAR(16) NOT NULL,
  remark        VARCHAR(1024) NULL,
  reviewer_id   BIGINT NOT NULL,
  create_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ai_review_record_idx_check ON ai_review_record(check_id);
CREATE INDEX ai_review_record_idx_form_time ON ai_review_record(form_id, create_time);
CREATE INDEX ai_review_record_idx_reviewer ON ai_review_record(reviewer_id);
CREATE TABLE log_audit (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  trace_id      VARCHAR(32) NOT NULL,
  user_id       BIGINT NULL,
  user_name     VARCHAR(64) NULL,
  action        VARCHAR(64) NOT NULL,
  resource_type VARCHAR(32) NULL,
  resource_id   VARCHAR(64) NULL,
  detail        TEXT NULL,
  ip            VARCHAR(64) NULL,
  user_agent    VARCHAR(512) NULL,
  result        VARCHAR(16) NOT NULL DEFAULT 'SUCCESS',
  cost_ms       INT NULL,
  create_time   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX log_audit_idx_user_time ON log_audit(user_id, create_time);
CREATE INDEX log_audit_idx_resource ON log_audit(resource_type, resource_id);
CREATE INDEX log_audit_idx_action_time ON log_audit(action, create_time);
CREATE INDEX log_audit_idx_time ON log_audit(create_time);
CREATE TABLE sys_config (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  config_key   VARCHAR(128) NOT NULL,
  config_value TEXT NOT NULL,
  value_type   VARCHAR(16) NOT NULL DEFAULT 'STRING',
  description  VARCHAR(255) NULL,
  update_by    BIGINT NULL,
  update_time  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (config_key)
);
