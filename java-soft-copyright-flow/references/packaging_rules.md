# 源码打包、双击程序与交付归集规则

版权中心不要求提交源码包或可执行程序，但登记完成后用户手上往往只剩三份鉴别材料，
原始工程散落在各处，日后维权或版本迭代无从取证。本规范打包**运行程序必要的代码**，
附一个快捷启动脚本，并**优先产出一个双击即可运行的程序**；
最后把源码包、程序与操作手册 PDF、代码文档 PDF 归集到以软件全称命名的文件夹。
申请表不纳入交付归集文件夹，保留在 `正式资料/` 原位。

## 一、产物形态

| 产出线 | 定位 | 失败处理 |
| --- | --- | --- |
| 最小源码 ZIP（`正式资料/程序源码/<软件全称>-完整源码.zip`） | **必需的程序产物** | 只依赖标准库 `zipfile`；一个必要代码文件都收集不到才报错退出；包内附 `start.bat`/`start.sh` |
| 双击程序（`<软件全称>.exe` 或 `<软件全称>-程序/` 目录） | **优先产物** | 优先单文件 exe；单文件失败退免安装目录；工具链全不可用则如实记录，不占位 |
| 交付归集文件夹（`正式资料/<软件全称>/`） | **交付产出** | 归集源码 ZIP、双击程序、操作手册 PDF、代码 PDF；申请表不纳入；缺项记入报告 |

双击程序的形式按技术栈决定：

- Python → `PyInstaller --onefile` 单文件 exe；
- Go → `go build` 单文件 exe；
- Node.js → `pkg` / `nexe` 单文件 exe；
- Java → `jpackage --type app-image` 免安装目录（内含 exe），或 Launch4j 包装 JAR（目标机需 JRE）；
- C#/.NET → `dotnet publish --self-contained -p:PublishSingleFile=true` 单文件 exe。

## 二、收录范围（仅运行程序必要的代码）

按项目实际形态选择，存在才复制，并保持原有相对路径：

| 类别 | 具体文件 |
| --- | --- |
| 依赖清单 | `requirements.txt` / `go.mod` / `go.sum` / `package.json` / `pom.xml` / `*.csproj`（按实际） |
| 后端源码 | `app/**` / `*.go` / `src/**` / `src/main/java/**` 等（按实际语言） |
| 运行资源与数据库脚本 | `schema.sql`、`data.sql`、配置、模板、静态页面与前端资源 |
| 前端源码（选 Vue 时） | `frontend/package.json`、`frontend/index.html`、`frontend/vite.config.js`、`frontend/src/**` |
| 快捷启动脚本 | 项目根 `start.bat`（Windows，默认）或 `start.sh`（类 Unix） |
| 排除声明 | 项目根 `.copyrightignore` |

构建/依赖描述虽非业务代码，但没有它无法安装依赖或编译，属于「运行程序必要」的组成部分，必须保留。
原生 HTML/CSS/JS 的前端代码通常在后端静态资源目录中，随资源目录一起收录，不另立目录。

## 三、明确不收录

打包脚本会排除凭据、构建产物、运行时数据、测试目录与常见过程文档，但锁文件仍可能被收录，
因此必须先建立最小源码暂存目录再调用脚本，不能把项目根目录直接传给 `--project`。

不收录以下内容：

- 过程文档与登记材料：`README.md`、`需求确认.md`、`测试报告.md`、`软件著作权申请资料/**`、
  各类 `.pdf`/`.docx`、打包报告等。
- 测试代码：`tests/`、`*_test.py`、`*_test.go`、`src/test/**`、`__tests__/` 等。
- 依赖与构建产物：`node_modules`、`.venv`、`venv`、`__pycache__`、`target`、`dist`、`build`、`bin`、`obj`、
  `.class`、`.pyc`、`.o`、`.exe`（构建产物）、`.map` 等。
- 锁文件：`package-lock.json`、`yarn.lock`、`pnpm-lock.yaml` 等——运行代码非必需，
  依赖版本以依赖清单为准。
- SQLite 运行时数据文件：`*.db`、`*.sqlite`、`*.sqlite3` 与**项目根 `data/`** 下的数据文件——
  由应用首次启动自动生成，表结构与初始数据已由 `schema.sql`/`data.sql` 表达。
  只排除项目根的 `data/`，业务代码中的 `app/data/` 等目录可能是源码，仍按普通源码收录。
- 缓存、日志、临时文件、`~$` 开头的 Office 临时文件。
- 凭据类文件：`.env`、私钥（`id_rsa` 等）、`.npmrc`、`.pem/.key/.pfx/.p12/.jks` 等；
  `.env.example` 这类模板同样不收录。
- 超过 20MB 的单文件（脚本默认 `--max-file-mb`）。

例外：项目根的 `start.bat` / `start.sh` 与 `.copyrightignore` 是允许随源码包分发的分发辅助文件，必须收录。

## 四、最小源码打包执行方式

第一步：建立 `软件著作权申请资料/source-staging/`，按第二节清单只复制必要代码，保持相对路径。
把项目根的 `start.bat`（或 `start.sh`）与 `.copyrightignore` 复制到暂存目录根，确保解压后与依赖清单同级。

第二步：先按第五节产出双击程序，再以暂存目录为 `--project` 运行脚本。命令中的 `python3` 为
macOS/Linux 写法；Windows 上改用 `py -3`，没有 `py` 启动器时用 `python`：

```bash
python3 ${SOFTWARE_SKILL_DIR}/scripts/package_deliverable.py \
  --project 软件著作权申请资料/source-staging \
  --analysis 软件著作权申请资料/analysis/project.json \
  --workdir 软件著作权申请资料 \
  --software-name "<软件全称>" \
  --version "<版本号>" \
  --exe-path "<第五节产物：exe 文件或免安装目录>"
```

- 已产出双击程序时用 `--exe-path` 登记，使打包报告、`生成报告.md` 与交付归集三处口径一致；
  不得在已产出程序时仍用 `--no-exe` 把报告写成「未生成」。
- 确实未能产出程序时省略 `--exe-path`，脚本按源码-only 打包并写明原因，不得用空文件占位。
- 脚本会自动在压缩包内附《源码归档说明.md》，该文件由脚本固定写入，不算项目代码；
  其余条目全部来自暂存目录中的必要代码。
- 脚本打包后会重新打开压缩包，校验可解压、条目数大于 1，并确认未混入依赖目录、凭据与运行时数据；
  校验失败即报错退出。
- 打包完成后删除 `软件著作权申请资料/source-staging/`，避免把非交付文件留在资料目录。
- 打包前确认主流程第 4 步的构建与逐功能测试已经通过。

## 五、双击程序打包

在源码 ZIP 之外，按技术栈产出双击程序。**必须真实构建，不得伪造或用空文件占位。**

### Python（PyInstaller）

```bash
pip install pyinstaller
pyinstaller --onefile --name "<软件全称>" ^
  --add-data "app/static;app/static" ^
  --add-data "schema.sql;." ^
  --add-data "data.sql;." ^
  app/main.py
```

- 产物在 `dist/<软件全称>.exe`；静态文件、SQL 脚本随包内相对路径读取。
- 若使用 FastAPI/uvicorn，入口脚本需以代码方式启动 uvicorn（不要依赖命令行参数）。
- 首次运行会在 exe 同级或临时解包目录创建 SQLite 文件；代码中应把数据目录定位到 exe 所在目录，
  避免写到 PyInstaller 临时解包目录导致数据丢失。

### Go

```bash
go build -ldflags="-s -w" -o "<软件全称>.exe" .
```

- 纯 Go SQLite 驱动（`modernc.org/sqlite`）不需要 cgo；若用 `mattn/go-sqlite3` 需安装 gcc。
- 单文件直接可运行，数据文件放 exe 同级 `data/`。

### Node.js

```bash
npx pkg . --targets node18-win-x64 --output "<软件全称>.exe"
```

- 静态资源与 SQL 需在 `package.json` 的 `pkg.assets` 中声明；
- 或使用 `nexe`，按官方文档把资源一起打包。

### Java

```bash
jpackage --type app-image --name "<软件全称>" ^
  --input target --main-jar "<软件全称>.jar" --main-class <启动类全名>
```

- 产出 `dist/<软件全称>/` 免安装目录，目录内 exe 双击可运行；
- `--type exe` 需要 WiX Toolset，缺失时用 `app-image`，不得因此停下；
- 或使用 Launch4j 包装 JAR，目标机需装 JRE。

### C#/.NET

```bash
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true
```

- 产物在 `bin/Release/.../publish/` 下，单文件可双击运行。

### 失败处理

- 单文件构建失败时，退而产出**免安装目录**（目录内 exe 可双击），并在打包报告中写明原因。
- 打包工具链全部不可用时，如实记录「未能产出双击程序」及原因，不得拿空文件或占位 exe 冒充；
  此时交付仍保留源码包与 `start.bat`，用户装好运行时后仍可运行。
- 程序产出后必须实际双击运行一次，覆盖「首次启动建库」「重复启动」「端口占用」三条路径；
  未能实测的分支写明原因。

## 六、交付归集文件夹

在 `软件著作权申请资料/正式资料/<软件全称>/`（软件全称即系统名）下归集：

| 内容 | 来源 | 说明 |
| --- | --- | --- |
| `<软件全称>-完整源码.zip` | `正式资料/程序源码/` | 含 `start.bat`/`start.sh`，原样复制 |
| 双击程序 `<软件全称>.exe` 或 `<软件全称>-程序/` | 构建产物目录 | 单文件或整个免安装目录，原样复制 |
| `<软件全称>_操作手册.pdf` | `正式资料/` | 原样复制 |
| `<软件全称>-代码.pdf` | `正式资料/` | 代码鉴别材料 PDF，原样复制 |

申请表（`申请表信息.docx`）不纳入交付归集文件夹，保留在 `正式资料/` 原位。
原位置文件保留，归集只做复制，不移动、不删除。缺哪个文件就在打包报告里记缺项，不得拿别的文件顶替。

## 七、外部归档与 GitHub 推送

前置条件：源码包与两份 PDF（操作手册、代码鉴别材料）已齐备，**且用户已明确确认归档与推送**。
未确认前不得复制到外部目录，不得 commit，不得 push。

### 归档范围（整个项目根，排除依赖与构建产物）

在 `D:\develop\my-notes\` 下新建以项目名称命名的文件夹，名称取《需求确认.md》确认的软件全称，
与 `正式资料/<软件全称>/` 同名，使两处叫法一致。该路径为默认归档位置，用户明确指定别处时按其指定执行。
归档内容为**整个项目根**，不再只挑三件交付物。

收录（存在即带，保持原有相对路径）：

| 类别 | 具体内容 |
| --- | --- |
| 源码与依赖清单 | 后端源码目录、`requirements.txt` / `go.mod` / `package.json` / `pom.xml` / `*.csproj` |
| 运行资源 | `schema.sql`、`data.sql`、配置、模板、静态页面、Vue 的 `frontend/` 源码 |
| 脚本与说明 | `start.bat` / `start.sh`、`.copyrightignore`、`README.md` |
| 过程文档 | `需求确认.md`、`测试报告.md` 等 |
| 软著资料 | `软件著作权申请资料/` 整个目录：草稿、截图、`analysis/`、`正式资料/`（Word、PDF、源码 ZIP、交付归集文件夹） |

排除（复制时跳过，不进仓库）：

| 类别 | 具体内容 |
| --- | --- |
| 依赖目录 | `node_modules`、`.venv`、`venv`、`__pycache__`、`.pytest_cache` |
| 构建产物 | `target`、`build`、`dist`、`bin`、`obj`、`*.pyc`、`*.class`、`*.o` |
| 数据库运行时文件 | `data/*.db`、`*.sqlite`、`*.sqlite3` |
| 缓存与临时文件 | 各类缓存目录、日志、`~$` 开头的 Office 临时文件 |
| 版本库元数据 | 项目自身的 `.git`（归档目录由 my-notes 仓库统一管理，不嵌套仓库） |

已归集进 `正式资料/<软件全称>/` 的 exe 属交付物，保留；只有 `dist/`、`build/` 这类构建目录才按目录整体排除。

归档前统计总大小与文件数：单文件超过 100MB（GitHub 硬上限）或总量明显过大时，先提示用户并可再排除
若干大文件，不得径直推送。若项目根本身已位于 `D:\develop\my-notes\` 之下，不复制自身，
直接以该项目文件夹入库，避免自己套自己。

### 推送流程

该目录已是 git 仓库，远端 `origin` 指向 GitHub，默认分支 `main`：

```bash
cd /d/develop/my-notes
git add "<软件全称>"
git status --short
git commit -m "新增 <软件全称> 项目与软著交付材料"
git push origin <当前分支>
```

- **只 add 本次新建的文件夹**，不用 `git add .` / `git add -A`；提交前用 `git status --short`
  确认待提交清单只有预期文件，出现无关改动先停下告知用户。
- 目标目录不存在、或 `.git` 缺失时停下告知用户，**不自行 `git init`、不新增或修改 remote**。
- `.gitignore` 已排除的内容不强行 `-f` 加入。
- 不写入任何凭据；认证失败引导用户自行配置（凭据管理器 / SSH key / `gh auth login`），
  不接受也不记录用户口令与 token。

### 失败处理

- 网络失败：报告具体报错，保留本地归档结果，由用户决定是否重试；不连续重试刷屏。
- 认证失败：如实说明，引导用户配置凭据，材料已在本地归档，不视为交付失败。
- 单个文件超过 GitHub 100MB 上限：报告超限文件名与体积，建议压缩或改用 Release 附件，
  不得因此静默跳过该文件后仍宣称推送成功。
- 任何失败都不得伪造 commit 记录或声称已推送。

### 结果记录

归档与推送结果写入打包报告：外部文件夹绝对路径、复制的文件数与总大小、按类别排除的项数、
commit 哈希与提交信息、推送分支、推送结果是成功还是失败及原因。同时说明项目原位文件与
`正式资料/` 未被移动，归档只是复制。

## 八、与登记口径的关系

- 申请表、代码鉴别材料、操作手册是登记材料；源码包与双击程序是交付/留档产物，报告中不得混为一谈。
- 快捷启动脚本、双击程序、`data/*.db` 属分发辅助或运行时产物，须写入 `.copyrightignore`，
  不计入源程序量与代码鉴别材料。
- 若 `src/`/`app/` 中已有历史遗留的启动引导代码，同样按 `.copyrightignore` 排除，
  但不影响源码包收录，且必须保证源码包解压后可编译运行。
- 不得为了让材料看起来「能直接运行」，而在申请表或操作手册中额外描述「双击运行」「启动引导」
  作为软件功能。登记材料只描述软件本身的业务功能。

## 九、快捷启动脚本规范

脚本放在项目根（与依赖清单同级），随最小源码 ZIP 分发。Windows 默认提供 `start.bat`，
类 Unix 可另附 `start.sh`。它只解决「解压后怎么跑起来」，不承载业务逻辑。

### 必须具备的行为

1. 切到脚本所在目录，保证从任意位置双击都能找到工程文件。
2. 按所选技术栈检查运行时与构建工具（Python / Go / Node / Java / .NET），
   缺失时用中文说明缺什么、到哪里装，并 `pause` 保留窗口。
3. SQLite 不需要数据库服务；确认项目目录可写（可创建临时文件测试），不可写时提示更换目录。
   数据文件由应用首次启动自动创建，脚本不建表。
4. 选 Vue 方案时：`frontend/node_modules` 不存在则先 `npm install`，再 `npm run build`。
5. 安装后端依赖并构建（Python：`pip install -r requirements.txt`；Go：`go build`；
   Node：`npm install`；Java：`mvn package`；.NET：`dotnet build`），失败时保留错误信息并退出。
6. 启动后端，轮询端口直到可访问（超时约 120 秒），再打开 `http://localhost:<port>`。
7. 端口被占用时，若已有服务在监听则直接打开页面；若是其他程序占用则明确报错，不静默失败。
8. 可重复执行：已启动时再次运行不会重复起一堆进程，至少能识别端口已被占用并给出提示。

### Windows 模板（以 Python 为例，其他语言替换运行时可执行文件与启动命令）

```bat
@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ========================================
echo   正在启动 <软件全称>
echo ========================================

where python >nul 2>nul
if errorlevel 1 (
    echo [错误] 没有找到 Python，请先安装 Python 3.10 或更高版本，并把 python 加入 PATH。
    pause
    exit /b 1
)

echo 检查项目目录写入权限...
echo. > .write_test
if errorlevel 1 (
    echo [错误] 当前目录不可写，请把源码包解压到有写权限的目录后再运行。
    pause
    exit /b 1
)
del .write_test >nul 2>nul

if exist "frontend\package.json" (
    if not exist "frontend\node_modules" (
        echo 第一次运行，正在安装前端依赖...
        pushd frontend
        call npm install
        popd
    )
    echo 正在构建前端...
    pushd frontend
    call npm run build
    popd
)

echo 正在安装后端依赖...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [错误] 后端依赖安装失败，请查看上面的错误信息。
    pause
    exit /b 1
)

echo 正在启动服务...
start "软件后端" cmd /k "python -m uvicorn app.main:app --host 127.0.0.1 --port 8080"

set PORT=8080
for /l %%i in (1,1,60) do (
    powershell -NoProfile -Command "if ((Test-NetConnection -ComputerName localhost -Port %PORT% -WarningAction SilentlyContinue).TcpTestSucceeded) { exit 0 } else { exit 1 }"
    if not errorlevel 1 goto ready
    timeout /t 2 >nul
)
echo [错误] 服务在 120 秒内没有启动成功，请查看后端窗口的错误信息。
pause
exit /b 1

:ready
echo 启动完成，正在打开浏览器...
start "" "http://localhost:%PORT%"
echo 如果浏览器没有自动打开，请手动访问 http://localhost:%PORT%
timeout /t 3 >nul
exit /b 0
```

其他技术栈只替换「运行时检查」与「启动命令」两处：

- Go：`where go` 检查，`start "后端" cmd /k "app.exe"`；
- Node：`where node`、`where npm`，`start "后端" cmd /k "npm start"`；
- Java：`where java`、`where mvn`，`start "后端" cmd /k "mvn spring-boot:run"`；
- .NET：`where dotnet`，`start "后端" cmd /k "dotnet run"`。

### 边界与约束

- 脚本不得写死业务数据、不得代替应用做业务初始化；建表与初始数据仍由 `schema.sql` / `data.sql` 完成。
- 脚本不得包含危险操作（如删除数据库、清空构建目录），除非用户明确要求。
- 脚本必须用 `.copyrightignore` 排除，不计入源程序量与代码鉴别材料。
- 打包后必须实际运行一次脚本，确认能构建、启动并打开页面；未实测的分支在打包报告中写明原因。

## 十、报告须记录的内容

- 暂存目录路径、最小源码包的路径、文件数、字节数，以及按语言/扩展名统计的代码清单。
- 排除项逐类计数：过程文档、测试代码、锁文件、依赖与构建产物、SQLite 数据文件、缓存、凭据等。
- 双击程序：产物形态（单文件 exe / app-image 目录）、文件名、构建命令、是否实测通过；
  未能产出时写明原因，不得写占位或伪造产物。
- 快捷启动脚本的文件名、职责范围、已加入 `.copyrightignore`、实测结果。
- 《源码归档说明.md》为脚本默认写入、非项目代码，需在报告中说明。
- `README.md` 未纳入源码包，运行命令以原项目 README 或主流程第 4 步记录为准。
- 交付归集文件夹 `正式资料/<软件全称>/` 的路径与文件清单；缺项写明原因，不得拿别的文件顶替。
- 外部归档：`D:\develop\my-notes\<软件全称>/` 的路径、复制文件数与总大小、排除项摘要、
  commit 哈希、推送分支与结果；
  推送失败时写明失败环节（网络 / 认证 / 体积超限）与当前状态。
