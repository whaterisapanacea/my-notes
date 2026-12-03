# 后端选型与项目结构规范

本规范解决「选什么后端、代码目录怎么摆」，不改变功能范围。
**后端语言不写死，按系统需求与本机环境选择，优先考虑能打包成双击即可运行的程序。**

## 一、后端选型

### 推荐顺序（Windows 本地交付）

| 优先级 | 技术栈 | 单文件 exe | 说明 |
| --- | --- | --- | --- |
| 1 | Python 3.10+ + FastAPI/Flask + SQLite | `PyInstaller --onefile` | 打包链最成熟，前端静态文件可一起打入；依赖需本机装 Python |
| 2 | Go 1.20+ + net/http/gin + SQLite（`modernc.org/sqlite`） | `go build` | 直接产出单文件 exe，无需运行时，启动快；代码量容易达标 |
| 3 | Node.js + Express + SQLite | `pkg` / `nexe` | 前端生态顺手；单文件体积较大，需 Node |
| 4 | Java 17+ + Spring Boot + SQLite | `jpackage --type app-image` / Launch4j | 需带 JRE，严格单文件较难；适合已有 Java 环境 |
| 5 | C#/.NET + SQLite | `dotnet publish --self-contained -p:PublishSingleFile=true` | Windows 原生体验好；需 .NET SDK |

### 选择依据

1. **能否方便产出双击程序**：优先单文件 exe，其次免安装目录。
2. **本机已装运行时**：已装 Python 就优先 Python，已装 Go 就优先 Go，避免额外安装。
3. **需求复杂度**：普通 CRUD 用 Python/Go 足够；复杂生态或已有 Java 团队再考虑 Java。
4. **代码量目标**：Go/Java 更容易写够 4000 行；Python 需要把功能做细，避免过短。
5. **SQLite 适配**：各语言都要能连 SQLite；Go 优先纯 Go 驱动，避免 Windows 上 cgo 编译问题。

选型结果写入 `需求确认.md`，写明理由，由用户确认。

## 二、前端形态（二选一）

- **形态 A：原生零构建** —— 默认优先。页面少、交互轻，以表格 + 查询区 + 弹窗表单为主，
  前端代码由后端静态资源目录托管，零构建、单进程运行。
- **形态 B：框架前端前后端分离** —— 页面多，状态、组件、路由复杂时用 Vue 3 + Vite，
  `npm install` + `npm run build` 后产物交给后端托管。

不要为了炫技引框架，也不要明明需要组件化却硬用原生堆砌。

## 三、各技术栈项目结构

### Python（推荐）

```
<项目名>/
├── requirements.txt
├── app/
│   ├── main.py                 # FastAPI/Flask 入口
│   ├── routers/<功能>.py       # 路由
│   ├── services/<功能>.py      # 业务校验
│   ├── dao/<功能>.py           # SQLite 访问（sqlite3 或 SQLAlchemy Core）
│   ├── models/<实体>.py
│   └── static/                 # 原生页面；Vue 构建产物也放这里
├── frontend/                   # 选 Vue 时：package.json、vite.config.js、src/
├── schema.sql / data.sql
├── data/                       # 运行时生成 app.db，不收录
├── start.bat / start.sh
├── .copyrightignore
└── README.md
```

### Go

```
<项目名>/
├── go.mod
├── main.go
├── internal/
│   ├── handler/<功能>.go
│   ├── service/<功能>.go
│   ├── dao/<功能>.go
│   └── model/<实体>.go
├── static/                     # 原生页面；Vue 构建产物也放这里
├── schema.sql / data.sql
├── data/
├── start.bat / start.sh
├── .copyrightignore
└── README.md
```

### Node.js

```
<项目名>/
├── package.json
├── src/
│   ├── app.js
│   ├── routes/<功能>.js
│   ├── services/<功能>.js
│   ├── dao/<功能>.js
│   └── models/<实体>.js
├── public/                     # 原生页面；Vue 构建产物也放这里
├── frontend/                   # 选 Vue 时
├── schema.sql / data.sql
├── data/
├── start.bat / start.sh
├── .copyrightignore
└── README.md
```

### Java（Spring Boot）

```
<项目名>/
├── pom.xml
├── src/main/
│   ├── java/<包名>/            # controller、service、dao、model、common
│   └── resources/
│       ├── application.properties
│       ├── schema.sql / data.sql
│       └── static/             # 原生页面；Vue 构建产物也放这里
├── frontend/                   # 选 Vue 时
├── data/
├── start.bat / start.sh
├── .copyrightignore
└── README.md
```

### C#/.NET

```
<项目名>/
├── <项目名>.csproj
├── Program.cs
├── Controllers/ Services/ Data/ Models/
├── wwwroot/                    # 原生页面；Vue 构建产物也放这里
├── schema.sql / data.sql
├── data/
├── start.bat / start.sh
├── .copyrightignore
└── README.md
```

## 四、落地注意点

1. **SQLite 统一放项目根 `data/app.db`**：应用启动时若 `data/` 不存在须先创建；
   项目根 `data/` 与其中的数据文件不进入源码包，也不计入源程序量；业务代码中的 `app/data/`
   等目录不受此限，仍按源码收录。
2. **建表与初始数据**：`schema.sql` 用 `CREATE TABLE IF NOT EXISTS`，主键 `INTEGER PRIMARY KEY AUTOINCREMENT`；
   `data.sql` 用 `INSERT OR IGNORE`，避免每次启动重复插入。
3. **代码量统计只算后端**：按语言选扩展名（`.py` / `.go` / `.js`（排除 frontend）/ `.java` / `.cs`），
   按非空行计，门槛 4000 行。
4. **打包暂存清单**：复制后端源码、依赖清单、资源、SQL、前端源码、`start.bat`/`start.sh`；
   不复制测试、文档、依赖目录、构建产物、SQLite 数据文件与凭据。
5. **双击程序**：Python 用 PyInstaller，Go 用 `go build`，Node 用 `pkg/nexe`，Java 用 `jpackage`/Launch4j，
   .NET 用 `dotnet publish`；单文件失败时退到免安装目录并记录原因。
6. **软著兼容性**：交给软著 skill 前确认 `analyze_project.py` 能识别所选语言的源码；
   若识别不全，以项目实际结构写入业务理解，并在测试报告中写明入口与源码目录。
