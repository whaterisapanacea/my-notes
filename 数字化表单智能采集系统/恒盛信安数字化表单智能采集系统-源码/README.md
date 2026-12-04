# 数字化表单智能采集系统 V1.0

企业内部信息采集平台：表单设计 → 发布分发 → 在线填报 → 校验 → AI 异常标记 → 人工复核 → 统计导出。
后端 Java 17 + Spring Boot，AI 检测微服务 Python + FastAPI，前端 Vue 3 + Vite，数据库 SQLite（内嵌，免安装）。

## 目录结构

```
恒盛信安数字化表单智能采集系统-源码/
├── form-platform/             Java 后端（多模块 Maven）
│   ├── form-api/              启动模块、控制器、配置、SQL 迁移脚本
│   ├── form-common/           公共工具（响应、异常、审计、缓存）
│   ├── form-security/         认证鉴权、JWT、加解密
│   ├── form-form/             表单模板、版本、权限、分享链接
│   ├── form-validation/       表单结构与字段校验
│   ├── form-submission/       提交主流程、访问控制
│   ├── form-data/             数据查询、导出、统计
│   ├── form-ai/               AI 检测编排、复核
│   └── form-system/           用户、角色、部门、审计、配置
├── form-ai-service/           Python AI 检测服务（可选，未启动时自动降级）
├── form-web/                  Vue 3 前端工程
├── start.bat                  一键启动脚本（清理端口→启动程序→打开浏览器）
└── .copyrightignore           源码打包排除清单
```

## 环境要求

- JDK 17、Maven 3.9+（后端构建）
- Node.js 18+ / npm（前端构建）
- Python 3.10+（仅 AI 检测服务需要）
- 不需要安装 MySQL、Redis、RabbitMQ 等任何外部服务

## 构建与启动（开发方式）

```bat
rem 后端
cd form-platform
mvn package -DskipTests
java -jar form-api/target/form-platform.jar

rem 前端（另开窗口）
cd form-web
npm install
npm run build
```

前端构建产物复制到 `form-platform/form-api/src/main/resources/static/` 后重新打包，后端会在
`http://127.0.0.1:8088` 同时提供接口与页面。开发调试也可用 `npm run dev`（5173 端口，代理到 8088）。

## 一键运行（打包版）

1. 双击 `start.bat`（脚本会先清理 8088 端口的残留进程）；
2. 或在程序目录双击 `数字化表单智能采集系统.exe`；
3. 浏览器自动打开 `http://127.0.0.1:8088/`。

首次启动会在程序目录下自动创建 `data/app.db`（SQLite）并建表灌入初始数据。

## 初始账号

| 账号 | 密码 | 角色 |
| --- | --- | --- |
| admin | admin123 | 超级管理员 |
| formadmin | form123 | 表单管理员 |
| auditor | audit123 | 审核员 |
| reporter | user123 | 填报用户 |

## AI 检测服务（可选）

```bat
cd form-ai-service
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

未启动时，后端会把 AI 检测结果标记为 DEGRADED 并继续正常运行，不影响提交。

## 接口清单

统一前缀 `/api/v1`：

- 认证：POST /auth/login、/auth/refresh、/auth/logout，GET /auth/me，PUT /auth/password
- 表单：GET/POST /forms，GET/PUT/DELETE /forms/{id}，PUT /forms/{id}/schema，POST /forms/{id}/publish、pause、resume、archive、validate、duplicate
- 版本：GET /forms/{id}/versions、GET /forms/{id}/versions/diff、POST /forms/{id}/versions/{versionId}/rollback
- 权限分享：GET/PUT /forms/{id}/permissions，GET/POST/PUT/DELETE /forms/{id}/share-links
- 公开填报：GET /public/forms/{code}，POST /public/forms/{code}/access、/draft、/submissions、/validate-unique
- 数据：POST /forms/{id}/submissions/query，GET/PUT/DELETE /forms/{id}/submissions/{sid}，统计 /forms/{id}/stats/*，导出 /forms/{id}/exports
- AI：GET /forms/{id}/ai/results、/ai/config，POST /forms/{id}/ai/results/{checkId}/review、retry
- 系统：GET /system/users、/roles、/depts、/audit/logs、/configs

## 数据库

- SQLite 单文件：程序目录下 `data/app.db`（可通过环境变量 `DATA_DIR` 指定目录）
- 表结构：`form-platform/form-api/src/main/resources/db/migration/V1__init_schema.sql`（19 张业务表）
- 初始数据：同目录 `V2__seed_data.sql`，由 Flyway 首次启动自动执行

## 操作说明

1. 登录后进入「我的表单」，可新建、搜索、按状态筛选；
2. 卡片上「设计」进入拖拽设计器，保存后发布；
3. 「数据」查看提交记录，可搜索、查看详情、删除、导出 Excel；
4. 「统计」查看提交概览、趋势、渠道与 AI 检测分布；
5. 「复核」对 AI 标记结果执行确认异常、误报或忽略；
6. 分享链接可在表单菜单中生成，访问 `/fill/{表单码}` 或 `/s/{token}` 填报。
