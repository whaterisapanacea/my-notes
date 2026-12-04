# -*- coding: utf-8 -*-
import json, io, sys

path = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料\草稿\代码文件选择.json"
with io.open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

reasons = {
    "main.go": "程序入口：参数解析、数据库打开与初始化、路由注册与静态资源托管，演示单进程启动全流程",
    "internal/handler/router.go": "全部 HTTP 路由注册，21 个功能模块的接口清单总览",
    "internal/handler/common.go": "接口层公共响应与分页处理",
    "internal/handler/static.go": "静态资源与首页文件服务",
    "internal/handler/xuesheng.go": "学员管理接口：增删改查与重名返回老编号",
    "internal/handler/kecheng.go": "课程、课表、提醒、作业、练习接口：含删除前关联检查",
    "internal/handler/jihua.go": "学习计划、学习时长统计与阶段目标达成度接口",
    "internal/handler/qiandao.go": "每日签到、补签卡、签到奖励接口",
    "internal/handler/jifen.go": "积分账户与流水接口",
    "internal/handler/xiangzhang.go": "勋章体系与获得记录接口",
    "internal/handler/shangcheng.go": "商城商品与积分兑换、好友助力接口",
    "internal/handler/jiazhang.go": "家长旁看关系、聚合详情与旁看留言接口",
    "internal/handler/baogao.go": "学习报告接口：周期小结生成与推送",
    "internal/service/qiandao.go": "签到结算核心：查重、连续打卡推算、积分入账、里程碑发放与勋章自动发放",
    "internal/service/duihuan.go": "补签卡使用、兑换结算、报告推送与海报生成服务",
    "internal/dao/db.go": "数据库打开、建库建表与初始数据灌入",
    "internal/dao/util.go": "数据访问公共工具：通用查询与分页",
    "internal/dao/xuesheng.go": "学员数据访问",
    "internal/dao/kecheng.go": "课程与关联数据访问：删除前逐类关联检查",
    "internal/dao/jihua.go": "计划、时长与目标数据访问：时长统计与达成度计算",
    "internal/dao/qiandao.go": "签到数据访问：连续打卡日期查询、里程碑查重",
    "internal/dao/jifen.go": "积分账户与流水数据访问：兑换事务（扣积分、减库存、写流水同一事务）",
    "internal/dao/xiangzhang.go": "勋章定义与获得记录数据访问",
    "internal/dao/shangcheng.go": "商城商品数据访问",
    "internal/dao/jiazhang.go": "旁看关系与留言数据访问、旁看详情聚合查询",
    "internal/dao/baogao.go": "学习报告数据访问：周期小结自动生成",
    "internal/dao/jiangli_check.go": "里程碑已发放查重",
    "internal/model/xuesheng.go": "学员数据模型",
    "internal/model/kecheng.go": "课程、课表、提醒、作业、练习数据模型",
    "internal/model/jihua.go": "计划、时长、目标数据模型",
    "internal/model/qiandao.go": "签到模型：连续打卡天数推算算法",
    "internal/model/jifen.go": "积分账户与成长值等级模型：四档门槛与升级进度计算",
    "internal/model/xiangzhang.go": "勋章数据模型",
    "internal/model/shangcheng.go": "商城商品数据模型",
    "internal/model/baogao.go": "学习报告数据模型",
    "internal/model/helper.go": "日期工具：今日、昨日与日期加减",
    "schema.sql": "数据库表结构定义：21 类业务表",
    "data.sql": "初始演示数据：学员、课程、勋章、商品等",
    "static/js/common.js": "前端公共逻辑：列表渲染、弹窗表单、分页与请求封装",
    "static/index.html": "首页：7 张功能入口卡片导航",
    "static/kecheng.html": "我的课程页：查询区、列表与弹窗表单",
    "static/qiandao.html": "每日签到页：我要签到按钮与连续打卡列表",
    "static/jifen.html": "积分账户页：账户列表与流水展开",
    "static/shangcheng.html": "兑换商城页：商品列表与行内兑换弹窗",
    "static/jiazhang.html": "家长旁看页：旁看详情聚合表与旁看留言",
}

selected_paths = set(reasons.keys())

backend_extra = [
    "internal/handler/baogao.go", "internal/handler/jiazhang.go",
    "internal/handler/jifen.go", "internal/handler/shangcheng.go",
    "internal/handler/xiangzhang.go", "internal/handler/xuesheng.go",
]
# 全部 Go 文件与 SQL 均入选
go_paths = [f["path"] for f in data["files"] if f["selection_tier"] == "backend"]
sql_paths = [f["path"] for f in data["files"] if f["selection_tier"] == "supplement"]
frontend_chosen = [
    "static/js/common.js", "static/index.html", "static/kecheng.html",
    "static/qiandao.html", "static/jifen.html", "static/shangcheng.html",
    "static/jiazhang.html",
]

all_selected = set(go_paths) | set(sql_paths) | set(frontend_chosen)

for f in data["files"]:
    p = f["path"]
    if p in all_selected:
        f["selected"] = True
        f["model_reason"] = reasons.get(p, "后端业务源码")
    else:
        f["selected"] = False
        f["model_reason"] = ""

with io.open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

sel = [f for f in data["files"] if f["selected"]]
total = sum(f["material_line_count"] for f in sel)
be = sum(f["material_line_count"] for f in sel if f["selection_tier"] != "frontend")
fe = sum(f["material_line_count"] for f in sel if f["selection_tier"] == "frontend")
print("selected files:", len(sel))
print("material lines:", total, "pages:", -(-total // 50))
print("backend lines:", be, "frontend lines:", fe, "frontend ratio: %.1f%%" % (100.0 * fe / total))
