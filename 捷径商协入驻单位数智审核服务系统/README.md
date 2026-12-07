# 捷径商协入驻单位数智审核服务系统

数字商协平台企业、机构单位入驻登记与多级审核业务系统，B/S 架构，本地单机运行。

## 技术栈

- 后端：Python 3.10+ / FastAPI，数据库 SQLite（内嵌，数据文件 `data/app.db` 首次启动自动生成）
- 前端：原生 HTML/CSS/JS，由后端静态目录托管，无构建步骤
- 打包：PyInstaller 单文件 exe，或用 `start.bat` 直接启动源码

## 启动

方式一（源码运行）：

```
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8080
```

方式二：双击 `start.bat`（自动装依赖、端口被占用自动顺延、打开浏览器）。

启动后访问 http://localhost:8080 ，演示账号：

| 账号 | 密码 | 角色 |
| --- | --- | --- |
| admin | admin123 | 管理员 |
| shenhe1 | 123456 | 审核员（初审） |
| shenhe2 | 123456 | 审核员（复审/终审） |
| wangqiang | 123456 | 申请人 |

## 功能与接口

| 功能 | 接口 |
| --- | --- |
| 登录/登出/当前用户/改密码 | /login、/logout、/userinfo、/miMa/update |
| 入驻申请列表/提交/修改/删除/撤回 | /dengji/list、/dengji/add、/dengji/update、/dengji/delete、/dengji/chehui |
| 差异化填报（企业/机构字段） | /dengji/ziLiao/get、/dengji/ziLiao/save |
| 资质材料上传/列表/删除/下载 | /dengji/wenJian/upload、list、delete、download |
| 审核待办/审核提交/流程配置 | /shenHe/daiBan、/shenHe/tiJiao、/shenHe/liuCheng |
| 档案列表/详情/代录建档/编辑/停用/启用/删除 | /dangAn/list、xinXi、add、update、tingYong、huifu、delete |
| 变更发起/列表/审批 | /bianGeng/add、/bianGeng/list、/bianGeng/shenHe |
| 操作历史（只读） | /liShi/list、/liShi/leiXing |
| 统计看板 | /tongJi/kanBan |
| 台账导出 CSV | /taiZhang/daochu |
| 账号管理/角色清单 | /yongHu/list、add、update、delete、/jiaoSe/list |
| 行业/地区字典 | /ziDian/hangYe/*、/ziDian/diFang/* |

## 说明

- 建表脚本 `schema.sql`、初始数据 `data.sql` 在应用启动时自动执行，重启不重复插入。
- 上传材料保存在 `data/uploads/`，属运行时数据，不进源码包。
- 审核流程默认三级：初审 → 复审 → 终审，终审通过自动建档归档。
