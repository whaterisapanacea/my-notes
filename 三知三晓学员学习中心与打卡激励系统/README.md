# 三知三晓学员学习中心与打卡激励系统

本地运行的学员学习工作台：课程与课表、学习计划与时长统计、每日签到与连续打卡、
积分账户与成长值等级、勋章体系、积分兑换商城、家长旁看、学习报告、成果海报与好友助力。

## 技术栈

- 后端：Go 1.27 + 标准库 net/http + SQLite（modernc.org/sqlite，纯 Go 驱动，无 cgo）
- 前端：原生 HTML/CSS/JS，后端 static/ 目录托管，零构建
- 数据库：SQLite 内嵌，数据文件 `data/app.db` 首次启动自动创建

## 启动

依赖已 vendored 进 go.sum 时可直接编译：

```bat
go build -o app.exe .
app.exe
```

首次拉依赖（需要联网）：

```bat
go mod tidy
go build -o app.exe .
```

或直接双击 `start.bat`：它检查 Go、编译、启动并打开浏览器。

## 访问

- 页面：`http://127.0.0.1:8080/`
- 端口默认 8080，可用 `app.exe -port 9000` 换端口
- 数据目录默认 `./data`，可用 `app.exe -data D:\data` 指定

## 接口清单（均为 JSON）

| 模块 | 接口 |
| --- | --- |
| 学员 | /xuesheng/list /add /update /delete /xuanze |
| 我的课程 | /kecheng/list /add /update /delete |
| 我的课表 | /kebiao/list /add /update /delete |
| 上课提醒 | /rangxing/list /add /update /delete |
| 作业任务 | /zuoye/list /add /update /delete |
| 练习记录 | /lianxi/list /add /update /delete |
| 学习计划 | /jihua/list /add /update /delete |
| 学习时长 | /shichang/list /add /update /delete /tongji |
| 阶段目标 | /mubiao/list /add /update /delete（达成度后端计算） |
| 每日签到 | /qiandao/list /daka /delete |
| 补签卡 | /buqian/list /add /update /delete /shiyong |
| 签到奖励 | /jiangli/list /add /update /delete |
| 积分账户 | /jifen/list /journal /xiangqing |
| 成长值等级 | /chengzhang/list（等级与升级进度后端计算） |
| 勋章体系 | /xiangzhang/list /add /update /delete /honor /honor/delete |
| 商城商品 | /shangcheng/list /add /update /delete |
| 兑换记录 | /duihuan/list；兑换动作 /duihuan/dahui |
| 家长旁看 | /jiazhang/list /add /update /delete /pinglun /pinglun/add /pinglun/update /pinglun/delete /xiangqing |
| 学习报告 | /baogao/list /add /update /delete /tuisong |
| 成果海报 | /haibao/list /add /update /delete /shengcheng /fenxiang |
| 好友助力 | /zhuli/list /add /update /delete |

列表接口统一返回 `{total, list}`，分页参数 `ye`、`daXiao`。

## 业务规则

- 每日签到 +10 积分，同时累加成长值；连续打卡满 7 天发 50 积分与「坚持之星」勋章，
  满 30 天发 200 积分与「学习小达人」勋章。
- 补签卡只能补昨天及以前没签过的日子，用卡后走同一套结算。
- 兑换扣积分、减库存、写流水，同一事务完成；积分不足或库存不足会被拦下。
- 好友助力单次 1-50 积分，进账户与流水。
- 成长值等级门槛：100 勤学之星、300 学霸达人、600 学习标兵、1000 学习大师。
- 阶段目标达成度 = 当前值 / 目标值，后端算好返回。

## 初始数据

`data.sql` 预置 5 名学员、3 门课程、课表、提醒、作业、练习、计划、时长、目标、
积分账户、成长值、4 枚勋章与 5 件商品，重启不会重复插入。
