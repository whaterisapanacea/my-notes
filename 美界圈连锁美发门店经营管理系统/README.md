# 美界圈连锁美发门店经营管理系统

面向连锁美发门店的经营管理系统，覆盖发型师管理、工位预约、剪染烫项目管理、会员储值、
开单收银、耗材管理、工单记录、门店营收统计、连锁统一配置九个业务模块。

## 一、运行环境

| 项目 | 要求 |
| --- | --- |
| JDK | 17 及以上（用到 Spring Boot 3.x，最低 17） |
| Maven | 3.8 及以上 |
| 数据库 | 无。SQLite 内嵌数据库，数据文件 `data/app.db` 首次启动自动生成，无需安装数据库服务 |
| 浏览器 | Chrome、Edge 等现代浏览器 |

前端是原生 HTML/CSS/JS，由后端同源托管，不需要 Node.js，也不需要 npm 构建。

## 二、启动步骤

### 1. 启动

数据库不需要手工建，程序第一次启动时会自动在 `data/` 目录下生成 `app.db`，
执行 `schema.sql` 建表、`data.sql` 灌入演示数据：

```bash
mvn -DskipTests package
java -jar target/meijiequan-1.0.jar
```

也可以直接用开发模式跑：

```bash
mvn spring-boot:run
```

### 2. 访问

启动后浏览器打开 <http://localhost:8080>，首页是今日概览，左上角导航栏切换各个功能。

数据文件在程序运行目录的 `data/app.db`，备份数据就是备份这个文件；
想清空重来，删掉 `data/` 目录再启动即可。

### 3. 快捷启动与免安装程序

- `start.bat`：双击启动。程序目录里有 exe 就直接跑 exe，没有就用本机 JDK 跑打好的 jar，
  连 jar 都没有会先调 `mvn package` 编译一次。
- 免安装程序目录 `美界圈连锁美发门店经营管理系统-程序/`：里面是 jpackage 打出来的
  `美界圈连锁美发门店经营管理系统.exe` 加一份内置 JDK 17 运行时，目标机器不用装 Java，
  双击 exe 就能运行。端口和「是否自动打开浏览器」在同目录的 `config.properties` 里改。

单文件 exe 需要 WiX Toolset 3.x，本机没有，所以交付的是免安装目录形态。

## 三、目录结构

```
src/main/java/meijiequan/
  MeijiequanApplication.java        启动类
  launcher/                          启动前自检与建库引导（分发辅助，不计入登记源程序量）
  common/                            公共工具
    ShuJuGongJu.java                 数字与字符串处理
    TongYongHuanZhuang.java          统一返回结构、分页结果
    DanWeiZhuanHuan.java             请求体参数提取
    LiuRongRiQiQiJie.java            宽松的日期解析
    RiQiPeiZhi.java                  Jackson 日期配置
  model/                             实体与请求对象
  dao/                               数据访问，SQL 直接写在这里
  service/                           业务逻辑与校验
  controller/                        接口层

src/main/resources/
  application.properties             数据库与端口配置
  schema.sql                         建表语句
  data.sql                           初始演示数据
  static/
    index.html                       首页
    css/style.css                    样式
    js/common.js                     公共脚本
    js/<功能>.js                     各功能页脚本
    pages/<功能>.html                各功能页
```

## 四、接口清单

接口统一返回 JSON，写操作返回 `{chengGong, xinXi}`，列表返回 `{rows, zongShu, ye, daXiao, yeShu}`。

### 门店

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /mendian/list | 门店列表 |
| GET | /mendian/jingying | 营业中的门店 |
| GET | /mendian/detail?id= | 门店详情 |
| POST | /mendian/add | 新增门店 |
| PUT | /mendian/update | 修改门店 |
| DELETE | /mendian/delete?id= | 删除门店 |
| POST | /mendian/zhuangtai | 改营业状态 |

### 发型师

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /faxingshi/list | 发型师列表，支持姓名/工号/手机关键字、门店、职级、状态筛选与分页 |
| GET | /faxingshi/all | 下拉框用的精简列表 |
| GET | /faxingshi/detail?id= | 发型师详情 |
| GET | /faxingshi/moRenTiCheng?zhiJi= | 按职级取默认提成比例 |
| POST | /faxingshi/add | 新增发型师 |
| PUT | /faxingshi/update | 修改发型师 |
| DELETE | /faxingshi/delete?id= | 删除发型师 |

### 工位预约

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /yuyue/list | 预约列表，支持日期范围、门店、发型师、状态筛选与分页 |
| GET | /yuyue/detail?id= | 预约详情 |
| POST | /yuyue/add | 新增预约，预约号后端生成 |
| PUT | /yuyue/update | 修改预约 |
| DELETE | /yuyue/delete?id= | 删除预约 |
| POST | /yuyue/status | 改预约状态 |

### 服务项目

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /xiangmu/list | 项目列表，支持名称/编码关键字、分类、状态筛选与分页 |
| GET | /xiangmu/all | 全部项目 |
| GET | /xiangmu/shangjia | 上架中的项目，开单时用 |
| GET | /xiangmu/fenlei | 项目分类 |
| GET | /xiangmu/detail?id= | 项目详情 |
| POST | /xiangmu/add | 新增项目 |
| PUT | /xiangmu/update | 修改项目 |
| DELETE | /xiangmu/delete?id= | 删除项目 |
| POST | /xiangmu/zhuangtai | 上下架 |

### 会员储值

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /huiyuan/list | 会员列表，支持卡号/姓名/手机关键字、等级、门店、状态筛选与分页 |
| GET | /huiyuan/all | 下拉框用的精简列表 |
| GET | /huiyuan/detail?id= | 会员详情 |
| POST | /huiyuan/add | 开新卡，卡号后端生成 |
| PUT | /huiyuan/update | 修改会员 |
| DELETE | /huiyuan/delete?id= | 删除会员 |
| POST | /huiyuan/dongjie | 冻结或解冻 |
| POST | /huiyuan/chongzhi | 充值，按等级自动算赠送 |
| GET | /huiyuan/chongzhi/list?huiYuanId= | 充值记录 |
| GET | /huiyuan/xiaofei/list?huiYuanId= | 储值消费流水 |

### 开单收银

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /kaidan/list | 工单列表，支持工单号/顾客关键字、日期范围、门店、发型师、支付方式、状态筛选与分页 |
| GET | /kaidan/detail?id= | 工单详情，含项目与耗材明细 |
| POST | /kaidan/suanjie | 试算金额 |
| POST | /kaidan/add | 开单收款 |
| POST | /kaidan/tuidan | 退单，回滚储值余额与耗材库存 |

### 耗材管理

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /haocai/list | 耗材列表，支持名称/编码/供应商关键字、分类、门店、低库存筛选与分页 |
| GET | /haocai/all | 下拉框用的精简列表 |
| GET | /haocai/fenlei | 耗材分类 |
| GET | /haocai/detail?id= | 耗材详情 |
| POST | /haocai/add | 新增耗材 |
| PUT | /haocai/update | 修改耗材 |
| DELETE | /haocai/delete?id= | 删除耗材 |
| POST | /haocai/ruku | 入库 |
| POST | /haocai/chuku | 出库 |
| GET | /haocai/liushui?haoCaiId= | 出入库流水 |

### 工单记录

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /gongdan/list | 工单列表，查询条件同开单收银 |
| GET | /gongdan/detail?id= | 工单详情 |
| POST | /gongdan/pingjia | 补录评分与评价 |

### 门店营收统计

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /yingshou/summary | 汇总卡片，默认最近 30 天 |
| GET | /yingshou/mendian | 各门店业绩 |
| GET | /yingshou/xiangmu | 项目分类收入与占比 |
| GET | /yingshou/faxingshi | 发型师业绩与提成 |
| GET | /yingshou/trend | 每日实收趋势，前端画柱状图 |
| GET | /yingshou/zhifufangshi | 支付方式分布 |

### 连锁统一配置

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /peizhi/list | 配置列表，支持分组与关键字筛选 |
| GET | /peizhi/all | 全部配置 |
| GET | /peizhi/fenlei | 配置分组 |
| GET | /peizhi/detail?id= | 配置详情 |
| GET | /peizhi/zhi?peiZhiJian= | 按键取值 |
| POST | /peizhi/add | 新增配置 |
| PUT | /peizhi/update | 修改配置 |
| DELETE | /peizhi/delete?id= | 删除配置，内置项不可删 |

### 首页概览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /shouye/gaikuang | 今日开单、实收、预约、低库存等概览 |
| GET | /shouye/zuijin | 最近开单记录 |

## 五、初始数据说明

`data.sql` 灌入一组可操作的演示数据：

- 3 家门店（中山路旗舰店、湖里万达店、集美银泰店），工位数分别为 8、6、6
- 12 名发型师，职级覆盖初级到总监，提成比例按职级设置
- 20 个剪染烫项目，分类含剪发、染发、烫发、护理、造型
- 30 名会员，等级分普通、银卡、金卡、黑金四档，余额与累计消费由充值与消费流水算出来
- 40 笔工单，覆盖最近 40 天，含储值卡、现金、微信、支付宝、银行卡五种支付方式，1 笔已退单
- 15 种耗材，含 3 种低于安全库存的
- 20 条连锁配置，分基础、收银、会员、预约、耗材五组

数据量大到能看出统计效果，又不至于多到没法手工核对。

## 六、业务规则要点

### 发型师

工号在连锁内唯一，手机号唯一。职级分初级、中级、高级、总监，对应默认提成 8%、12%、15%、20%，
可以在页面上手工改。有未结束预约或已收款工单的发型师不能删，只能改成离职。

### 工位预约

预约号格式 `YY+yyMMdd+4 位序号`，由后端生成。同一门店、同一发型师、同一工位在预约时段前后 30 分钟内
不能重复排，已取消和已完成的除外。预约时间不能早于当前时间。工位号不能超过所属门店配置的工位数。
状态按待确认 → 已确认 → 已到店 → 已完成一步步流转，未完成状态可以取消。

### 服务项目

项目编码唯一，会员价不得高于标准价，时长 15～480 分钟。被工单引用过的项目删不掉，只能下架，
下架项目不能在新开单里选。

### 会员储值

卡号格式 `MJQ+6 位数字`，后端生成。一个手机号只能开一张卡。充值金额 1～50000 元，
赠送金额按等级自动算（普通 0%、银卡 3%、金卡 5%、黑金 8%），也可以手工指定。
冻结的会员不能充值也不能开单消费，有余额的会员不能删。

### 开单收银

项目明细至少一行，数量 1～10，单价默认取会员价（会员）或标准价（散客）。折扣是 0.5～1 的打折系数，
应收 = 原价合计 × 折扣，保留两位小数。实收不能小于应收。储值卡支付会校验会员状态与余额，
扣余额、加累计消费、写消费流水。耗材明细可选，出库数量不能超过库存，开单时自动扣库存并写流水。
退单只针对已收款工单，储值退回到余额、耗材按原数量退回库存，原工单保留可查。

### 耗材

编码唯一，库存数量、安全库存、进价都不能为负，出库数量不能超过库存。
入库和出库都写流水，记着类型、数量、前后库存、关联工单号、经办人与时间。
库存小于等于安全库存的算低库存，列表页可以单独筛。

### 工单记录

展示所有工单及明细、收款信息。只能补录 1～5 星评分和评价文字，不能改金额与明细。已退单的工单不能评价。

### 营收统计

统计口径是开单时间，默认最近 30 天。退单不计入营收，单独计数。门店汇总给开单数、原价合计、
实收合计、客单价；项目分类汇总给笔数、金额、占比；发型师业绩给工单数、实收、提成。

### 连锁配置

配置键唯一，只能是小写字母、数字和下划线且以字母开头。内置键不能删，值可以改。
数值类配置有范围校验：预约间隔 15～120 分钟、会员折扣 0.5～1、最低充值金额 1～1000 元、
报表默认天数 1～365、退单时限 0～365 天。门店下面有发型师、会员或工单时不能删，只能停业。

## 七、常见问题

**启动报端口占用**：8080 被别的程序占了，改 `application.properties` 里的 `server.port`。
或者先关掉占用 8080 的进程。

**中文变成乱码**：`application.properties` 里已强制 UTF-8 编码，`schema.sql` 和 `data.sql`
也都是 UTF-8 编码保存，一般不会出现乱码。

**想换个端口**：改 `application.properties` 里的 `server.port`，打包后生效。

**数据重复了**：程序启动时会执行 `schema.sql` 和 `data.sql`。`schema.sql` 用的是 `CREATE TABLE IF NOT EXISTS`，
`data.sql` 用的是 `INSERT OR IGNORE`，重复启动不会产生重复数据。想重来一遍就把 `data/` 目录删掉再启动。

**改了页面没生效**：静态资源在 jar 包里，改完要重新 `mvn package` 再启动。

**换一台电脑用**：把整个程序目录拷过去，双击即可运行，`data/app.db` 会自动重建演示数据。
