---
name: java-soft-copyright-flow
description: >
  根据用户给出的系统名称与功能特点，自行选择后端语言与框架（不再写死 Java），
  配合 SQLite 内嵌数据库与前端（原生 HTML/CSS/JS 或 Vue 等框架）实现可在本机完整运行的系统；
  选型优先考虑后续能打包成双击即可运行的程序（单文件 exe 优先）。
  只实现列出的功能但做深做全，后端代码不低于 4000 行（按所选语言计，前端不限），
  代码去 AI 化（业务名用拼音、list 等基础名保留英文、口语化中文注释、单行不过长），
  编译并逐接口、逐页面测试通过后，新建独立会话调用 software-copyright-materials skill 撰写软著申请资料，
  最后由主会话打包最小源码、附快捷启动脚本，并优先产出可双击运行的程序，
  把源码包、程序、操作手册 PDF、代码文档 PDF 归集到以软件全称命名的交付文件夹（申请表不纳入），
  用户确认后把整个项目（含软著资料，排除依赖与构建产物）归档到 `D:\develop\my-notes\<项目名称>\` 并推送 GitHub。
  触发词：根据功能实现系统、造软件、前后端系统、Python 项目、FastAPI、Go 项目、Node 项目、Java 项目、
  SQLite、PyInstaller、单文件 exe、去AI化代码、写完软件申请软著、软件著作权申请资料、软著材料、功能变软件再申软著。
  不适用于纯前端项目，也不适用于专利、商标等非软件著作权事项。
license: MIT
metadata:
  short-description: 需求 → 多语言后端+SQLite 系统 → 本地测试 → 软著资料 → 源码与双击程序交付
  version: "3.0.0"
---

# 前后端系统实现 → 软著资料 全流程

本 skill 把「一句话需求」变成「能在本机完整跑起来的真实前后端系统」，再交给软著 skill 生成申请资料。
详细规则放于 `references/`，按阶段读取；本文件只保留跨阶段原则与严格顺序化的步骤。

- 后端选型与项目结构：[references/project_layout.md](references/project_layout.md)
- 去 AI 化编码规范：[references/deai_rules.md](references/deai_rules.md)
- 源码打包、双击程序与交付归集：[references/packaging_rules.md](references/packaging_rules.md)
- 新建会话交接提示词模板：[references/handoff_prompt.md](references/handoff_prompt.md)

## 核心原则

- **只做列出的功能**，不新增与需求无关的功能（登录、权限、日志、消息、第三方接口等一律不加）。
  但在列出的功能范围内**做深做全**：列表、查询、新增、编辑、删除、分页、表单校验、错误提示、前后端交互、
  初始数据都要真实可用，不能只是空壳接口。
- **禁止空接口与假接口**：编写代码时不得出现空接口（方法体为空、只返回 `None`/`null` 或空集合、
  没有任何实现的接口）与假接口（返回写死数据的桩方法、被注释掉真实逻辑的占位实现、
  留 `TODO` 待补的占位）。每个接口都要有真实可运行的逻辑，数据来自 SQLite 或真实计算；
  前端每个页面/组件都要真实调用接口并渲染真实数据，不得用写死的假数据蒙混过关。
- **后端语言不写死**：由 agent 根据系统功能、复杂度、本机环境与打包需求自行选择，
  并在 `需求确认.md` 写明选型与理由，交用户确认。**选型优先考虑能打包成双击即可运行的程序**。
  推荐顺序（Windows 本地交付）：
  1. **Python 3.10+ + FastAPI/Flask + SQLite** → `PyInstaller --onefile` 产出单文件 exe，最省事；
  2. **Go 1.20+ + net/http/gin + SQLite（纯 Go 驱动）** → `go build` 直接产出单文件 exe，无需运行时；
  3. **Node.js + Express + SQLite** → `pkg`/`nexe` 产出单文件 exe，依赖体积较大；
  4. **Java 17+ + Spring Boot + SQLite** → `jpackage --type app-image` 或 Launch4j，需带 JRE，单文件较难；
  5. **C#/.NET** → `dotnet publish --self-contained -p:PublishSingleFile=true` 产出单文件 exe。
  本机已装哪种运行时优先用哪种；都没装时优先引导安装 Python（最轻、打包链最成熟）。
- **代码量下限**：**后端代码不低于 4000 行（按所选语言计，按非空行统计）**；前端代码量不限。
  不足时在已列功能内补全边界处理、查询条件、服务层校验、DAO/SQL 与业务规则，不编造功能或复制粘贴凑数；
  仍不足则停下向用户说明并请求扩展功能范围。
  （4000 行也是软著代码鉴别材料的现实需要：代码按每页 50 行排版，前后各 30 页共 60 页，
  至少需 3000 行不成段重复的代码；4000 行留出余量，剔除注释后仍能撑满 60 页。）
- **去 AI 化**：业务相关的变量、方法、类/函数名、JS 函数与 CSS 类名用汉字拼音命名；
  `list`、`map`、`id`、`url` 这类基础名直接用英文，不必转成 `liebiao`。
  中文注释口语化、简短、只在必要处写；不写模板式文档注释、花哨横幅注释、炫技式链式调用。
  单行代码建议不超过 100 个字符，超长要拆行。详见 `references/deai_rules.md`。
- **前后端 + 数据库必须真跑起来**：数据库统一用 SQLite（内嵌，无需安装服务，数据文件随项目自动生成）。
  前端形态由 agent 判断：页面少、交互轻用原生 HTML/CSS/JS（后端静态资源托管，零构建）；
  页面多、状态/组件/路由复杂用 Vue 3 + Vite（独立 `frontend/` 工程，构建产物交给后端托管）。
  不要为了炫技引框架，也不要明明需要却硬用原生堆砌。
- **自动建表灌数据**：用 `schema.sql` + `data.sql`；SQLite 数据文件首次启动自动创建，
  建表用 `CREATE TABLE IF NOT EXISTS`，初始数据用 `INSERT OR IGNORE`，避免重启重复建表/插入。
- **先测试，再软著**：构建通过、API 逐个通过、浏览器里逐功能操作通过之前，不得进入软著资料阶段。
- **交付三件套**：最小源码 ZIP、最简快捷启动脚本、**优先产出的双击可运行程序**（单文件 exe 优先，
  做不到单文件时产出免安装 app-image 目录）；过程文档、测试代码、依赖目录、构建中间产物、凭据不进源码包。
  可执行程序与快捷启动脚本属分发辅助，须写入 `.copyrightignore`，不计入源程序量与代码鉴别材料。

## ⛔ 强制人工确认点

涉及选择、补充与确认的阶段必须先停下，把 `STOP_FOR_USER` 与 `NEXT_ACTION` 原样告知用户并等待回复。
禁止「用户不回复就按默认值继续」。用户回复后再进入下一步。

必须停下的环节共五处：

1. `needs`：需求表与选型方案生成后，用户须确认功能清单、操作范围、软件全称、版本号，
   以及**后端语言/框架、前端形态、打包目标**。
2. `project`：存在多个可能的目录，或用户未指明项目位置时，须由用户指定项目根目录。
3. `tested`：构建、API 测试、前端逐功能操作全部通过后，用户须确认成果并同意进入软著阶段。
4. `copyright-fields`：新建会话前，用户须确认软件全称、版本号、著作权人
   （软著 skill 仍会再确认硬件/环境等字段；截图由该 skill 的执行者完成并记录）。软件全称含商标文字时，
   按软著 skill 的商标核查规则由用户在「去除商标文字」与「保留原名称并提供商标证明」之间选择。
5. `delivered`：软著材料与源码包齐备、第 6 步第四步交付归集完成后，须汇报清单并等用户确认，
   用户明确同意后才执行外部归档与 GitHub 推送（第 6 步第五步）。未经确认不得复制到
   `D:\develop\my-notes`，不得 commit 或 push。

SQLite 不需要账号、端口或建库，故不设数据库参数确认点。

## 工作流

### 1. 需求收集与选型确认

用户提供：系统名称 + 功能/特点列表。收到后整理为 `需求确认.md`，表格列：

| 功能点 | 列表字段 | 查询条件 | 新增/编辑字段 | 删除规则 | 对应接口 | 对应页面 |
| --- | --- | --- | --- | --- | --- | --- |

同时给出**选型方案**：

- 后端语言与框架（按核心原则的推荐顺序，结合本机已装运行时与单文件打包成熟度选择）；
- 前端形态（原生或 Vue）；
- 打包目标（单文件 exe / app-image / 仅快捷启动脚本）；
- 软件全称（软著用，可与系统名不同）、版本号（默认 `V1.0`）、项目根目录（默认系统名拼音文件夹）；
- 每个功能的字段、查询条件、校验规则是否有特殊要求；是否需要初始演示数据（默认需要）。

每种选择都要写明理由，尤其是「为什么选这个后端语言、为什么能打包成双击程序」。

`STOP_FOR_USER` / `NEXT_ACTION`：把需求表与选型方案展示给用户，等确认后再写项目。
本阶段确定的软件全称、版本号、功能清单、技术栈要一路带到软著阶段，避免两处不一致。

### 2. 环境检查

按第 1 步选定的技术栈检查对应运行时与构建工具，**不要检查未选用的语言**：

| 技术栈 | 检查命令 |
| --- | --- |
| Python | `python --version`、`pip --version`、`pyinstaller --version`（打包用，缺则提示安装） |
| Go | `go version` |
| Node.js | `node -v`、`npm -v` |
| Java | `java -version`、`mvn -version`（或 `gradle -version`） |
| C#/.NET | `dotnet --version` |

- SQLite 是内嵌库，**不需要安装服务、账号、密码或端口**；数据文件由应用首次启动自动创建，
  只需确认项目目录可写。
- 选 Vue 时另外检查 Node/npm。
- 运行时或构建工具缺失时停止，告知 Windows 下的安装方法与版本要求；用户装好后再继续。
- **打包工具也要提前确认**：Python 需 PyInstaller（`pip install pyinstaller`）、Go 自带 `go build`、
  Node 需 `pkg`/`nexe`、Java 需 `jpackage`（JDK 17+）或 Launch4j、.NET 用 `dotnet publish`。
  打包工具缺失时提示安装命令，由用户确认后安装；不得等到第 6 步才发现打不了包。
- 依赖下载（pip/npm/go mod/Maven）首次需联网；失败时说明网络或镜像配置后重试。

本步骤无数据库参数确认点，检查通过后直接进入第 3 步。

### 3. 生成前后端项目

按选定技术栈创建项目结构，**前端形态二选一**，详细规范见
[references/project_layout.md](references/project_layout.md)。通用结构：

```
<项目名>/
├── <依赖清单>                 # requirements.txt / go.mod / package.json / pom.xml / *.csproj
├── <后端源码目录>             # app/、main.go、src/、src/main/java/ 等，按语言
├── <资源目录>                 # schema.sql、data.sql、静态页面与前端资源
├── frontend/                  # 选 Vue 时：package.json、vite.config.js、src/
├── start.bat / start.sh       # 快捷启动脚本
├── .copyrightignore           # 排除 start.bat、生成的 exe、data/*.db 等分发辅助
└── README.md                  # 仅本地说明，不进最小源码包
```

各技术栈的最小结构：

- **Python**：`requirements.txt`、`app/main.py`（FastAPI/Flask 入口）、`app/routers/`、`app/services/`、
  `app/dao/`、`app/models/`、`app/static/`（原生前端或 Vue 构建产物）、`schema.sql`、`data.sql`。
- **Go**：`go.mod`、`main.go`、`internal/handler/`、`internal/service/`、`internal/dao/`、`internal/model/`、
  `static/`、`schema.sql`、`data.sql`；SQLite 驱动优先用纯 Go 的 `modernc.org/sqlite`，避免 cgo。
- **Node.js**：`package.json`、`src/app.js`、`src/routes/`、`src/services/`、`src/dao/`、`src/models/`、
  `public/`、`schema.sql`、`data.sql`；SQLite 用 `better-sqlite3` 或 `sqlite3`。
- **Java**：`pom.xml`、`src/main/java/<包名>/`（controller/service/dao/model）、`src/main/resources/`
  （`application.properties`、`schema.sql`、`data.sql`、`static/`）。
- **C#/.NET**：`*.csproj`、`Program.cs`、`Controllers/`、`Services/`、`Data/`、`Models/`、
  `wwwroot/`、`schema.sql`、`data.sql`。

约束：

- 依赖保持最小，只引运行与所选框架必需的库；不引与需求无关的 ORM、Swagger、Lombok 等。
- SQLite 连接配置写在各语言对应位置，数据文件统一放项目内 `data/app.db`；
  应用启动时若 `data/` 不存在须先创建。
- `schema.sql` 用 SQLite 方言：`CREATE TABLE IF NOT EXISTS`、`INTEGER PRIMARY KEY AUTOINCREMENT`；
  `data.sql` 用 `INSERT OR IGNORE`，避免重启重复插入。
- 后端分层按语言习惯组织（入口/路由 → 服务 → 数据访问），职责清晰即可，不写用不到的抽象层。
  每个功能一套接口，路径用短拼音，如 `/yonghu/list`、`/yonghu/add`、`/yonghu/update`、`/yonghu/delete`。
- 前端：原生方案用 `static/` 下页面 + JS，`fetch` 调接口；Vue 方案在 `frontend/` 建 Vue 3 + Vite 工程，
  构建产物交给后端托管。两种方案都要有列表、查询、分页、新增/编辑、删除确认、成功/失败提示、空状态与加载状态。
- **页面润色**：去掉 AI 模板感，别堆"渐变 + 毛玻璃 + emoji"三件套，别写营销腔标题；
  文案用真实业务用语，空状态和错误提示写具体原因；表格紧凑、按钮顺手、配色字号分主次。
- 所有源码按 `references/deai_rules.md` 编写。
- **代码量检查**：只统计后端代码，按非空行计，按语言选择命令。例如：

  ```powershell
  # Python
  (Get-ChildItem -Recurse -File -Filter *.py -Path <后端目录> |
    Where-Object { $_.FullName -notmatch '\\frontend\\|\\\.venv\\|\\venv\\' } |
    Get-Content | Where-Object { $_.Trim() -ne '' }).Count
  # Go
  (Get-ChildItem -Recurse -File -Filter *.go -Path <后端目录> |
    Get-Content | Where-Object { $_.Trim() -ne '' }).Count
  # Java
  (Get-ChildItem -Recurse -File -Filter *.java -Path <后端目录> |
    Get-Content | Where-Object { $_.Trim() -ne '' }).Count
  ```

  门槛为非空行 **不低于 4000**；不足时按上面的方向补足，不新增无关功能、不复制粘贴凑数。
- `README.md` 写：运行时与构建工具要求、启动命令、前端构建与访问地址、接口清单、初始数据说明、操作说明。

### 4. 构建与本地测试

按所选技术栈执行构建与启动命令（README 中写明实际命令）：

| 技术栈 | 构建 | 启动 |
| --- | --- | --- |
| Python | `pip install -r requirements.txt` | `uvicorn app.main:app --port 8080` 或 `python app/main.py` |
| Go | `go build -o app.exe` | `.\app.exe` |
| Node.js | `npm install`、`npm run build`（如有） | `npm start` 或 `node src/app.js` |
| Java | `mvn -q -DskipTests package` | `mvn spring-boot:run` 或 `java -jar target/*.jar` |
| C#/.NET | `dotnet build` | `dotnet run` |

- SQLite 数据文件首次启动自动创建，直接启动并轮询 `http://localhost:8080` 直到可访问。
- **API 测试**：用 `Invoke-RestMethod`（或 `curl.exe`）逐接口测正常用例 + 边界用例
  （空参数、不存在的 id、重复数据等），并回查 SQLite 确认数据真的落库。
- **前端测试**：原生或 Vue 构建产物用 `http://localhost:8080`；Vue dev server 用 `http://localhost:5173`
  （以实际端口为准）。用浏览器工具逐功能实际操作：打开页面 → 查询 → 新增 → 编辑 → 删除 → 观察列表与提示；
  确认页面与数据库一致。浏览器工具不可用时，请用户自行操作并反馈。
- 把接口、请求、期望、实际返回、前端操作步骤与结果写入 `<项目根目录>/测试报告.md`。
- 任一失败 → 修代码 → 按所选栈重新构建 → 重测，直到全部通过；通过后停止应用进程，释放端口。
- `STOP_FOR_USER` / `NEXT_ACTION`：汇报项目路径、技术栈、后端代码行数、测试报告路径、通过/失败数，
  等用户确认后才进入第 5 步。

### 5. 新建会话调用软著 skill

用户确认后，用 `subagent` 工具新建一个**独立会话**（这就是「新建会话」）：

- `agent`: `general`
- `description`: `软著资料撰写`
- `prompt`: 用 [references/handoff_prompt.md](references/handoff_prompt.md) 的模板，填入项目根目录绝对路径、
  软件全称、版本号、著作权人、功能清单、**实际技术栈（后端语言/框架、数据库、前端形态、打包方式）**、
  后端代码行数、测试报告路径。

在该新会话中：

- 先调用 `skill` 工具加载 `software-copyright-materials`；若当前环境没有 `skill` 工具，则直接读取
  `software-copyright-materials` skill 目录下的 `SKILL.md`（与本 skill 同级，按实际安装位置定位）并严格遵循。
- 软著 skill 规定的强制人工确认点一处都不能省（含 environment、project、business、
  application-fields、code-selection、screenshot-method、markdown 共七处）；需要用户确认/补充时，
  把 `STOP_FOR_USER` 与 `NEXT_ACTION` 原样返回给主会话（由主会话转达用户），不得自行假设或默认继续。
- 前端是本地 Web 页面，截图方式优先选「浏览器自动化截图能力」；该能力不可用时不要求用户选方式，
  改为请用户提供截图或记录 skip（按软著 skill 当前规则）。
- 所有材料写入 `<项目根目录>/软件著作权申请资料/`，不得写到别处。
- 子会话返回后，主会话把待确认问题转达用户；收到答复后，用返回的 `sessionID` 继续同一子会话。

最终向用户汇报：项目路径、技术栈、后端代码行数、构建与测试结果、软著资料目录路径与关键文件清单。

### 6. 源码打包、双击程序与交付归集

软著子会话完成、材料验证通过后，由主会话执行打包与交付归集（规则详见
[references/packaging_rules.md](references/packaging_rules.md)）。

**第一步：最小源码暂存。** 不能直接把项目根传给脚本，否则 README、需求确认、测试报告、软著资料
等非运行必需文件会被收录。在 `软件著作权申请资料/source-staging/` 下只复制：

- 后端源码目录与依赖清单（`requirements.txt` / `go.mod` / `package.json` / `pom.xml` / `*.csproj`）；
- 资源与数据库脚本（`schema.sql`、`data.sql`、静态页面、模板、必要配置）；
- 选 Vue 时：`frontend/package.json`、`frontend/index.html`、`frontend/vite.config.js`、`frontend/src/**`；
- 项目根 `start.bat`（或 `start.sh`）与 `.copyrightignore`。

不复制：测试代码、README、需求确认、测试报告、`软件著作权申请资料/**`、锁文件、依赖目录
（`node_modules`、`.venv`、`venv`、`__pycache__`、`target`、`bin`、`obj`）、构建产物、SQLite 数据文件
（`*.db`、`*.sqlite`、`*.sqlite3`、`data/`）、PDF/DOCX、缓存、日志与凭据。

**第二步：产出双击可运行程序（优先单文件 exe）。** 必须真实构建，不得伪造或用占位文件：

- Python：`pyinstaller --onefile --name <软件全称> --add-data "<静态目录>;<包内静态目录>" <入口.py>`，
  前端静态文件与 `schema.sql`/`data.sql` 一并打入；产物 `dist/<软件全称>.exe`。
- Go：`go build -ldflags="-s -w" -o <软件全称>.exe`，单文件直接可运行。
- Node.js：`pkg` 或 `nexe` 打包入口与静态资源，产出单文件 exe。
- Java：优先 `jpackage --type app-image --name <软件全称> --input <jar目录> --main-jar <jar>`，
  产出免安装目录（内含 exe）；或 Launch4j 包装 JAR（目标机需 JRE）。
- C#/.NET：`dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true`。
- 单文件失败时退而产出免安装目录，并在报告中写明原因；工具链全部不可用时如实记录，不得拿空文件冒充。
- 程序构建完成后实际双击运行一次，确认能启动、能建库、能打开页面；未实测的分支写明原因。

**第三步：打包最小源码 ZIP 并登记可执行程序。** 脚本自动附《源码归档说明.md》，该说明由脚本固定写入，
不算项目代码。命令中的 `python3` 为 macOS/Linux 写法；Windows 上改用 `py -3`，无 `py` 启动器时用 `python`：

```bash
python3 ${SOFTWARE_SKILL_DIR}/scripts/package_deliverable.py \
  --project 软件著作权申请资料/source-staging \
  --analysis 软件著作权申请资料/analysis/project.json \
  --workdir 软件著作权申请资料 \
  --software-name "<软件全称>" \
  --version "<版本号>" \
  --exe-path "<第二步产物：exe 文件或免安装目录>"
```

- 第二步已产出程序时，用 `--exe-path` 把它登记进打包报告，使报告、交付归集与实际产物一致；
  不得在已产出程序时仍用 `--no-exe` 让报告写成「未生成」。
- 第二步确实未能产出程序时省略 `--exe-path`，脚本按源码-only 打包并在报告中写明原因。
- 脚本打包后会重新打开压缩包，校验可解压、条目数大于 1，并确认未混入依赖目录、凭据与运行时数据；
  校验失败即报错退出，须修复后重跑。
- 打包完成后删除 `软件著作权申请资料/source-staging/`。

**第四步：交付归集。** 在 `软件著作权申请资料/正式资料/<软件全称>/` 下归集：

- `正式资料/程序源码/<软件全称>-完整源码.zip`（含 `start.bat`/`start.sh`）；
- 双击程序：单文件 exe，或整个免安装目录（目录名建议 `<软件全称>-程序`）；
- `<软件全称>_操作手册.pdf`；
- `<软件全称>-代码.pdf`。

申请表不纳入交付文件夹，保留在 `正式资料/` 原位。归集只复制、不移动、不删除；缺项记入打包报告，
不得拿别的文件顶替。

**第五步：外部归档与 GitHub 推送（须用户确认后才执行）。** 前四步完成、材料齐备后先汇报清单，
停下等用户确认；用户明确同意归档与推送后，才执行以下动作：

- 在 `D:\develop\my-notes\` 下新建以项目名称命名的文件夹（取《需求确认.md》确认的软件全称，
  与 `正式资料/` 下的归集文件夹同名，避免两处叫法不一致），把**整个项目根**复制进去，
  不只挑三件交付物：源码、依赖清单、`schema.sql`/`data.sql`、`start.bat`、`README.md`、
  `需求确认.md`、`测试报告.md`，以及 `软件著作权申请资料/` 整个目录（含 Word、PDF、截图、
  草稿与源码 ZIP）一并带上。
- 复制时排除依赖与构建产物，否则仓库臃肿且逼近 GitHub 限制：`node_modules`、`.venv`、`venv`、
  `__pycache__`、`target`、`build`、`dist`、`bin`、`obj`、`*.pyc`、`*.class`、`data/*.db`、
  `*.sqlite*`、缓存、日志与 Office 临时文件。已归集进 `正式资料/<软件全称>/` 的 exe 属交付物，保留。
- 归档前统计总大小；单文件超过 100MB（GitHub 硬上限）或总量明显过大时先提示用户，
  由用户决定是否再排除若干大文件，不得径直推送。
- 该目录已是 git 仓库，远端 `origin` 指向 GitHub，默认分支 `main`。推送流程：
  `git add "<软件全称>"` → `git commit -m "新增 <软件全称> 项目与软著交付材料"` →
  `git push origin <当前分支>`。
- **只 add 本次新建的文件夹**，不用 `git add .` / `git add -A`，避免把无关改动一并提交；
  提交前 `git status` 确认待提交清单只有预期文件。
- `D:\develop\my-notes` 不存在或其 `.git` 缺失时停下告知用户，**不自行 `git init`、不新增或修改 remote**。
- 推送失败（网络、认证、单文件超 GitHub 100MB 限制等）时如实报告原因与已完成的本地归档，
  不反复重试，不伪造成功；认证问题引导用户自行配置，不索取也不写入任何凭据。
- 归档只复制，`正式资料/` 与项目原位文件保持不动；归档与推送结果（文件夹路径、复制的文件数、
  总大小、排除项、commit 哈希、推送分支与结果）写入打包报告。

**登记与统计口径**：可执行程序、启动脚本属分发辅助，须写入 `.copyrightignore`，不计入源程序量与代码鉴别材料；
申请表、操作手册、代码材料只描述软件业务功能，不得把"双击运行""启动引导"写成软件功能。

最终向用户汇报：项目路径、技术栈、后端代码行数、构建与测试结果、软著资料目录路径、最小源码包文件数与体积、
双击程序是否生成及产物形态、交付归集文件夹路径与文件清单，以及外部归档文件夹路径与 GitHub 推送结果。

## 须询问用户的情形

- 功能描述含糊、无法映射到具体字段、接口与页面时，要求用户补充。
- 存在多个项目候选目录或用户未指定位置时，要求指定项目根目录。
- 选型涉及多套可行技术栈且用户有偏好时，给出建议并请用户确认。
- 所选运行时、构建工具或打包工具缺失、依赖下载失败时，要求用户安装或处理环境后继续。
- SQLite 数据目录不可写或数据文件损坏时，先排查目录权限与文件占用，仍失败再要求用户处理环境。
- 需求确认、测试成果、软著字段、归档推送四处确认点，必须等用户明确回复。
- 后端代码量经补足仍低于 4000 行时，向用户说明并请求扩展功能范围，不编造代码凑数。
- 双击程序无法按单文件产出、只能退到免安装目录时，向用户说明原因并请其确认交付形态。
- 软著 skill 提出的任何确认/补充要求，一律转达用户，不代为决定。
- 外部归档与 GitHub 推送属对外动作，推送前须用户明确同意；推送失败的原因须如实转达，不得代为了事。

## 反向约定

第 4 步的构建与测试属于实现的一部分，由 agent 直接执行并当场记录，不列入询问范围；
只有测试结果汇报后的「是否进入软著阶段」才需要用户确认。

第 6 步的第一至四步（暂存、打包、产出双击程序、交付归集）属本地文件操作，由主会话直接执行；
只有第五步的「复制到 `D:\develop\my-notes` 并推送 GitHub」需要用户确认，未确认前一律不动。
