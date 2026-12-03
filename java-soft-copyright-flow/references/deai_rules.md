# 去 AI 化编码规范（多语言后端 + SQLite + 原生前端 / Vue 前端）

目标：让产出的代码像一个普通中国开发者在日常项目里手写出来的样子，而不是模型批量生成的模板代码。
下面规则优先级高于社区惯用的「优雅写法」；可读性以「同事能看懂」为准，不以「范式正确」为准。

## 1. 命名

**基础名例外**：`list`、`map`、`id`、`url`、`key`、`value`、`index`、`data`、`count` 这类通用基础变量名
直接用英文即可，不需要转成拼音（「列表」写 `list`，不要写 `liebiao`）。业务名称才用拼音，如 `mingCheng`、`jiaGe`。

### 后端（按所选语言）

通用规则：**业务名用拼音，基础名用英文，接口路径用短拼音/英文**；命名习惯随语言：

- Python：函数/变量用下划线拼音，如 `cha_xun()`、`tian_jia()`、`ming_cheng`、`yong_hu_id`；
  类名用拼音首字母大写，如 `YongHuService`、`DingDanDao`；模块文件名用功能拼音，如 `yonghu.py`。
- Go：导出名用拼音首字母大写，如 `ChaXun`、`YongHu`；内部函数/变量用小驼峰拼音，
  如 `chaXun`、`mingCheng`、`yongHuId`；包名用短拼音，如 `yonghu`、`dingdan`。
- Node.js：函数/变量用小驼峰拼音，如 `chaXun()`、`tianJia()`、`mingCheng`、`yongHuId`；
  文件名用功能拼音，如 `yonghu.js`。
- Java：类名拼音首字母大写（`YongHuController`、`ShangPinService`），方法/变量小驼峰拼音
  （`chaXun()`、`mingCheng`）；包名全小写短拼音（`xitong.yewu`），避免 `com.example.demo`。
- C#/.NET：类名/方法名用拼音首字母大写（`YongHuController`、`ChaXun`），局部变量小驼峰拼音。
- 常量少量即可，用拼音大写（`ZUI_DA_SHU_LIANG` 或 `MAX_SHU_LIANG` 均可）。
- 接口路径统一用短拼音/英文，如 `/yonghu/list`、`/shangpin/add`、`/dingdan/query`。

### 前端 HTML / CSS / JS

- 变量名、函数名也用拼音或拼音 + 少量英文，如 `chaXun()`、`tianJia()`、`shanChu()`、
  `biaoGe`、`moTaiChuang`、`dangQianYe`、`xuanZhongHang`、`jiaZaiZhong`。
- DOM 的 `id`、`class` 用拼音短名，如 `id="yonghu-biao"`、`class="anniu chaxun-anniu"`、
  `class="tianjia-motaichuang"`。CSS 类名全小写、中划线连接。
- 文件名用功能拼音，如 `yonghu.html`、`yonghu.js`、`shangpin.html`；Vue 工程里组件/视图文件名也用功能拼音，
  如 `YongHuList.vue`、`ShangPinForm.vue`。
- 采用 Vue 时，`ref` / `data` / `methods` / `computed` 里的变量名同样用拼音（如 `chaXun()`、`mingCheng`、
  `biaoShuJu`），组件名用拼音首字母大写；框架 API（`ref`、`computed`、`onMounted` 等）保持原样，不要翻译。
- 不要为了「地道」把业务词全翻成英文长名（如 `getUserInformationById` 这种），业务词用拼音；
  但基础名（如 `list`）保持英文，不要为了统一而转成 `liebiao`。

## 2. 注释

- 只在逻辑不直观处写中文短句，例如：

  ```java
  // 先看有没有重名的，有就把老的返回，别再插一条
  ```

  ```javascript
  // 先问一句再删，免得手滑
  ```

  ```python
  # 先看有没有重名的，有就把老的返回，别再插一条
  ```

- 禁止模板式文档注释：Javadoc（`/** 用户控制器…… @author ... */`）、Python 的大段 docstring、
  Go 的模板注释、C# 的 XML 注释，都只写必要的，不写「本类用于……提供增删改查功能」这类套话。
- 禁止横幅式分隔注释（`// ========== 用户模块 ==========`）、emoji、破折号、"值得注意的是"、"总之"、
  "本类用于……"这类套话。
- 不要每一个方法都配注释；一个项目里只有三五处注释是正常的。
- HTML/CSS 几乎不写注释；JS 里只在容易踩坑的地方写一句。

## 3. 结构与代码量

- 后端默认分层：入口/路由 → Service → Dao，按所选语言的习惯组织，职责划分一致。
  每层只写真实用到的代码，不搞接口 + 实现分离、抽象工厂、策略模式等「为了扩展而扩展」的结构。
- 不引与需求无关的库：Java 不引 Lombok/Swagger/JPA，Python 不引重型 ORM，Go 不引多余框架，
  Node 不引一堆中间件；直接返回列表、字典/对象或朴素字符串即可。
- 简单循环和基础集合（`list`/`map`/`dict`/`slice`）够用，不用炫技式链式调用或过度封装。
- **后端代码不低于 4000 行（按所选语言计）**（前端代码量不限，不参与统计）。行数按**非空行**
  （剔除空行）计，与软著 skill 的「源程序量」口径（剔除注释与空行）基本一致。这是下限，不是靠灌水达标：
  - 每个功能要有完整的列表、查询、分页、新增、编辑、删除、校验、错误提示；
  - 前端每个功能一个页面 + 一个 JS，包含表格、表单弹窗、查询区、分页条、状态提示、空状态；
  - SQL 要有建表、约束、索引与初始数据；Service 要有真实的校验与业务规则。
  - 后端行数不足时，重点补 Service 校验、Dao 查询与边界处理、实体与辅助类，不新增无关功能，不复制粘贴凑数。
- 测试依赖按所选语言的常规方式保留在依赖清单里即可，除非逻辑复杂否则不写测试用例文件。

## 3.1 单行长度（影响软著代码文档排版）

- 单行代码**不超过 100 个字符**（建议控制在 80 字符左右）；超过就拆成多行，不要为省行数硬挤在一行。
- 常见拆法：方法参数逐个换行、长 `fetch`/SQL 字符串拼接拆行、长条件判断拆成多个 `if` 或换行、
  长 `return` 与链式调用拆行、超长中文注释拆成两行短句。
- 原因：软著代码鉴别材料按固定字号与每页行数渲染，超长行会在 PDF/Word 里折行，破坏对齐与分页，排版很难看。
- 注意：拆行会自然增加行数，这是正常的；但不要把一行随意拆成多行来凑 4000 行下限。

## 4. 数据库相关

- 用 `schema.sql` 建表、`data.sql` 灌初始数据；各语言在应用启动时执行这两个脚本
  （Python/Node 用启动钩子，Go 在 main 里执行，Java 用 `spring.sql.init.mode=always`，.NET 在启动时执行）。
  SQLite 数据文件首次启动时自动创建，无需建库或手动执行脚本。
- 建表语句用 SQLite 方言：主键写 `INTEGER PRIMARY KEY AUTOINCREMENT`，不要用 `AUTO_INCREMENT`、
  `ENGINE=InnoDB` 等 MySQL 专有语法；类型用 `TEXT`、`INTEGER`、`REAL` 即可。
- SQL 直接写在 Dao 里，用各语言对应的轻量访问方式：Python 用 `sqlite3`、Go 用 `database/sql`、
  Node 用 `better-sqlite3`、Java 用 `JdbcTemplate`、.NET 用 `SqliteCommand`。
  不引重型 ORM。SQL 关键字大写、字段名小写是正常风格。
- SQL 里的中文注释会在软著代码材料中被剔除，不影响材料，但别写成长篇说明。

## 5. 允许的示例风格

### Java

```java
@RestController
@RequestMapping("/yonghu")
public class YongHuController {

    private final YongHuService fuWu;

    public YongHuController(YongHuService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public List<YongHu> list(@RequestParam(required = false) String mingCheng,
                             @RequestParam(defaultValue = "1") int ye,
                             @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunList(mingCheng, ye, daXiao);
    }

    @PostMapping("/add")
    public String tianJia(@RequestBody YongHu y) {
        // 电话重复就别加了，省得后面分不清
        if (fuWu.dianHuaYiCunZai(y.getDianHua())) {
            return "这个电话已经有了";
        }
        fuWu.tianJia(y);
        return "加好了";
    }
}
```

### Python（FastAPI）

```python
from fastapi import APIRouter, Request
from pydantic import BaseModel

router = APIRouter(prefix="/yonghu")


class YongHuIn(BaseModel):
    ming_cheng: str
    dian_hua: str


@router.get("/list")
def list_yong_hu(request: Request, ming_cheng: str = "", ye: int = 1, da_xiao: int = 10):
    return request.app.state.yong_hu_service.cha_xun_list(ming_cheng, ye, da_xiao)


@router.post("/add")
def tian_jia(request: Request, y: YongHuIn):
    # 电话重复就别加了，省得后面分不清
    if request.app.state.yong_hu_service.dian_hua_yi_cun_zai(y.dian_hua):
        return {"ok": False, "msg": "这个电话已经有了"}
    request.app.state.yong_hu_service.tian_jia(y.ming_cheng, y.dian_hua)
    return {"ok": True, "msg": "加好了"}
```

### JavaScript

```javascript
async function chaXun(ye) {
  let mingCheng = document.getElementById('mingCheng').value.trim();
  let html = '';
  try {
    let r = await fetch('/yonghu/list?mingCheng=' + encodeURIComponent(mingCheng)
      + '&ye=' + ye + '&daXiao=10');
    let data = await r.json();
    for (let i = 0; i < data.length; i++) {
      html += '<tr><td>' + data[i].mingCheng + '</td></tr>';
    }
    document.getElementById('yonghu-biao').innerHTML = html;
  } catch (e) {
    alert('查询失败了，等会儿再试');
  }
}
```

要点：方法短、直接、返回朴素对象或字符串；注释是给人看的提醒，不是文档生成材料。

## 6. 反面清单（出现即改）

- 满屏框架注解 / 空实现 / 一堆 `TODO`。
- 空接口与假接口：方法体为空、只返回 `None`/`null` 或空集合、返回写死数据的桩方法、
  被注释掉的占位实现、留 `TODO` 待补的接口，一律禁止；每个接口都要真实实现，
  数据来自 SQLite 或真实计算，前端不得用写死的假数据蒙混。
- 每个类顶部大段文档注释（Javadoc/docstring/Go doc），或 README 里写
  「本项目采用分层架构，具有高内聚低耦合特性」。
- 过度对称的命名（`UserService` / `UserServiceImpl` / `UserController` / `UserMapper` 全套）。
- 用 `Optional.ofNullable(x).orElseGet(() -> ...)` 之类把简单判空写复杂。
- 加用户没说的功能：登录、Token、角色权限、操作日志、全局异常处理、分页插件、参数校验框架。
- 未经需求判断就引框架/UI 库，或明明需要复杂交互却硬用原生堆出一坨；框架选型要有理由，
  禁止大段复制模板代码或引入与需求无关的 UI 库。
- 生成明显不是人写的代码特征：`@Generated`、类注释里出现 "AI"、"Copilot"、"generated by" 等字样。
- 为凑 4000 行而复制粘贴重复代码块、写空函数、加无用字段。
- 单行超过 100 字符、长 SQL 或长字符串全挤在一行，导致软著代码文档折行错位。
