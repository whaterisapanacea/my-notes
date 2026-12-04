# -*- coding: utf-8 -*-
import json, io

# 1) 申请表信息.md 主要功能补充三角度组织
md = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料\草稿\申请表信息.md"
with io.open(md, "r", encoding="utf-8") as f:
    text = f.read()

old_head = "➤软件的主要功能：本软件为本地运行的学员学习工作台，覆盖学员学习全过程的数据管理与激励闭环。"
new_head = "➤软件的主要功能：本软件为本地运行的学员学习工作台，按学生、老师、家长三个使用角度组织，首页提供三个入口卡片，覆盖学员学习全过程的数据管理与激励闭环。"
assert old_head in text
text = text.replace(old_head, new_head)

old_student = "一是学习基础管理：学员管理维护基础数据；我的课程维护课程名、课程类型、任课教师、上课时间、上课地点与状态，有课表、提醒、作业、练习或时长关联时禁止删除并提示关联表名；我的课表把课程排进每周星期与节次；上课提醒记录提醒时间、方式与状态。"
new_student = "一是老师端教学管理：学员管理维护学员基础数据并重名返回老编号，有关联数据时删除被拦截并提示关联表名；我的课程维护课程名、课程类型、任课教师、上课时间、上课地点与状态，有课表、提醒、作业、练习或时长关联时禁止删除并提示关联表名；我的课表把课程排进每周星期与节次；上课提醒记录提醒时间、方式与状态；布置作业按课程记录布置日期、截止日期与完成状态；学员学习情况按学员聚合签到天数、连续打卡、累计时长、当前积分、成长值与等级，供老师一览全班。二是学生端学习过程记录：练习记录记录练习类型、时长、得分与记录日期；学习计划管理起止时间、目标描述与进度；学习时长记录每次学习时长并提供累计时长、学习天数、日均时长统计；阶段目标设定目标值与当前值，达成度由后端按当前值除以目标值计算并以百分比展示。"
assert old_student in text
text = text.replace(old_student, new_student)

old_checkin = "三是打卡激励：每日签到每天一次，签到加 10 积分并同步累加成长值，连续打卡天数按日期推算；补签卡只能补昨天及以前没签过的日子，用卡后走同一套结算；连续打卡满 7 天发 50 积分与坚持之星勋章、满 30 天发 200 积分与学习小达人勋章，已发过的里程碑不重发；签到奖励页可登记每日签到、连续打卡、作业按时完成、练习满分、好友助力等奖励。四是激励账户与积分商城："
new_checkin = "三是学生端打卡激励：每日签到每天一次，签到加 10 积分并同步累加成长值，连续打卡天数按日期推算；补签卡只能补昨天及以前没签过的日子，用卡后走同一套结算；连续打卡满 7 天发 50 积分与坚持之星勋章、满 30 天发 200 积分与学习小达人勋章，已发过的里程碑不重发；签到奖励页可登记每日签到、连续打卡、作业按时完成、练习满分、好友助力等奖励。四是学生端激励账户与积分商城："
assert old_checkin in text
text = text.replace(old_checkin, new_checkin)

old_parent = "五是家长旁看与成果输出：家长旁看建立旁看关系并按全部内容、学习报告、打卡记录、积分成长四档设置权限，旁看详情聚合展示课程数、连续打卡、当前积分、成长值、等级与报告数，旁看留言可增删；学习报告按周期生成小结并可推送，推送记流水；成果海报自动生成文案并可标记已分享；好友助力单次 1 至 50 积分入账户与流水。"
new_parent = "五是家长端旁看与成果输出：家长旁看建立旁看关系并按全部内容、学习报告、打卡记录、积分成长四档设置权限，旁看详情聚合展示课程数、连续打卡、当前积分、成长值、等级与报告数，旁看留言可增删；学习报告按周期生成小结并可推送，推送记流水；成果海报自动生成文案并可标记已分享；好友助力单次 1 至 50 积分入账户与流水。双击程序启动后自动打开浏览器首页页面，全部页面导航条统一为首页、学生端、老师端、家长端四个入口，当前角度高亮。"
assert old_parent in text
text = text.replace(old_parent, new_parent)

with io.open(md, "w", encoding="utf-8") as f:
    f.write(text)
print("application md updated")

# 2) 代码文件选择.json：新增 4 个前端页面，删除旧 xuesheng.html 条目
sel = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料\草稿\代码文件选择.json"
with io.open(sel, "r", encoding="utf-8") as f:
    data = json.load(f)

files = data["files"]
# 移除旧 xuesheng.html 条目
files = [f for f in files if f["path"] != "static/xuesheng.html"]

add = {
"static/student.html": "学生端门户页：我的课程、每日签到、积分与成长、勋章体系、兑换商城、学习计划、好友助力学功能入口卡片",
"static/teacher.html": "老师端门户页：课程管理、布置作业、学员学习情况、学员管理功能入口卡片",
"static/xuesheng-qingkuang.html": "学员学习情况页：老师端按学员聚合签到天数、连续打卡、累计时长、当前积分、成长值与等级的列表页",
"static/xuesheng-guanli.html": "学员管理页：老师端学员基础数据维护与积分账户开户（替代旧 xuesheng.html）",
}
existing = {f["path"] for f in files}
for p, reason in add.items():
    if p not in existing:
        # 估算行数
        import os
        full = os.path.join(r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统", p)
        with io.open(full, "r", encoding="utf-8") as fh:
            n = sum(1 for line in fh if line.strip())
        files.append({"path": p, "selected": True, "line_count": n,
                      "material_line_count": n, "priority": 80,
                      "selection_tier": "frontend", "evidence": "普通源码文件",
                      "model_reason": reason})

data["files"] = files
with io.open(sel, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

sel_files = [f for f in files if f["selected"]]
fe = [f for f in sel_files if f["selection_tier"] == "frontend"]
total = sum(f["material_line_count"] for f in sel_files)
fe_lines = sum(f["material_line_count"] for f in fe)
print("selected:", len(sel_files), "frontend:", len(fe), "fe lines:", fe_lines, "total:", total, "ratio: %.1f%%" % (100.0*fe_lines/total))
