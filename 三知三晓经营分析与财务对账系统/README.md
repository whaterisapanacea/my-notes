# 三知三晓经营分析与财务对账系统

本地运行的经营分析与财务对账系统，覆盖校区/课程/渠道管理、六类经营指标看板、支付与订单流水、双向对账（长短款与漏单识别）、实收与课消差额核对、退费申请审批与进度追踪、发票开具与税务信息、报表导出、异常预警与经营日报推送。

## 运行要求

- Python 3.10 或更高版本
- 无需安装数据库，SQLite 数据文件首次启动自动生成

## 启动

```bat
start.bat
```

或手动：

```bat
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8080
```

启动后浏览器访问 http://localhost:8080

## 接口清单

| 模块 | 接口 |
| --- | --- |
| 校区管理 | /xiaoqu/list、/xiaoqu/add、/xiaoqu/update、/xiaoqu/shan_chu |
| 课程管理 | /kecheng/list、/kecheng/add、/kecheng/update、/kecheng/shan_chu |
| 渠道管理 | /qudao/list、/qudao/add、/qudao/update、/qudao/shan_chu |
| 经营看板 | /kanban/zhibiao、/kanban/list、/kanban/huizong |
| 支付流水 | /zhifu/list、/zhifu/tongji |
| 订单流水 | /dingdan/list、/dingdan/tongji |
| 双向对账 | /duizhang/list、/duizhang/changduankuan_list、/duizhang/oudan_list、/duizhang/paiban、/duizhang/save |
| 差额核对 | /chae/list、/chae/paiban |
| 退费管理 | /tuifei/shenqing_list、/tuifei/add、/tuifei/shenpi_list、/tuifei/shenpi、/tuifei/jindu_list、/tuifei/wancheng |
| 发票管理 | /fapiao/list、/fapiao/add、/fapiao/shan_chu |
| 税务信息 | /shuiwu/list、/shuiwu/add、/shuiwu/update、/shuiwu/shan_chu |
| 报表导出 | /baobiao/leixing、/baobiao/daochu |
| 异常预警 | /yujing/list、/yujing/paiban、/yujing/save、/yujing/mark |
| 经营日报 | /ribao/list、/ribao/shengcheng、/ribao/peizhi_list、/ribao/peizhi_add、/ribao/peizhi_update、/ribao/peizhi_delete |

## 初始数据

首次启动自动执行 `schema.sql` 建表、`data.sql` 灌入演示数据（校区 3 个、课程 5 门、渠道 3 个、订单与支付流水各 20 笔、看板数据、对账单、退费申请、发票、税务信息、预警与日报等），重启不会重复插入。
