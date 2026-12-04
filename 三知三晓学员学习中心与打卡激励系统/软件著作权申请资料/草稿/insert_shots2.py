# -*- coding: utf-8 -*-
import re, io

base = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料"
md_path = base + r"\草稿\操作手册.md"

module_of = {
    "xuesheng": "学员管理", "kecheng": "我的课程", "kebiao": "我的课表", "rangxing": "上课提醒",
    "zuoye": "作业任务", "lianxi": "练习记录", "jihua": "学习计划", "shichang": "学习时长",
    "mubiao": "阶段目标", "qiandao": "每日签到", "buqian": "补签卡", "jiangli": "签到奖励",
    "jifen": "积分账户", "chengzhang": "成长值等级", "xiangzhang": "勋章体系",
    "shangcheng": "兑换商城", "duihuan": "兑换记录", "jiazhang": "家长旁看",
    "baogao": "学习报告", "haibao": "成果海报", "zhuli": "好友助力",
    "student": "学生端门户", "teacher": "老师端门户", "index": "首页",
    "xuesheng-qingkuang": "学员学习情况",
}
png_by_module = {
    "学员管理": "xuesheng-guanli.png", "我的课程": "kecheng.png", "我的课表": "kebiao.png",
    "上课提醒": "rangxing.png", "作业任务": "zuoye.png", "练习记录": "lianxi.png",
    "学习计划": "jihua.png", "学习时长": "shichang.png", "阶段目标": "mubiao.png",
    "每日签到": "qiandao.png", "补签卡": "buqian.png", "签到奖励": "jiangli.png",
    "积分账户": "jifen.png", "成长值等级": "chengzhang.png", "勋章体系": "xiangzhang.png",
    "兑换商城": "shangcheng.png", "兑换记录": "duihuan.png", "家长旁看": "jiazhang.png",
    "学习报告": "baogao.png", "成果海报": "haibao.png", "好友助力": "zhuli.png",
    "学员学习情况": "xuesheng-qingkuang.png",
}

with io.open(md_path, "r", encoding="utf-8") as f:
    text = f.read()

# 1) 替换占位为图片引用（按当前章节标题匹配模块）
lines = text.split("\n")
current = None
out = []
pat = re.compile(r"【(图 7-\d+) 截图预留：([^】]+)】")
for line in lines:
    s = line.strip()
    m = re.match(r"^### \d+\.(.+)$", s)
    if m:
        current = m.group(1).strip()
    im = pat.search(line)
    if im:
        fig, desc = im.group(1), im.group(2)
        png = png_by_module.get(current)
        if png:
            line = pat.sub("", line)
            line = line + "\n![" + fig + " " + desc + "](../截图/" + png + ")"
    out.append(line)
text = "\n".join(out)

# 2) 所有图片按出现顺序统一重编号
def renumber(match):
    global counter
    counter += 1
    caption = match.group(1)
    rest = caption.split(" ", 1)[1] if " " in caption else caption
    return f"![图 7-{counter} {rest}]({match.group(2)})"

counter = 0
text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", renumber, text)

with io.open(md_path, "w", encoding="utf-8") as f:
    f.write(text)

figs = re.findall(r"!\[图 7-(\d+)", text)
print("figures:", len(figs), "max:", max(int(x) for x in figs) if figs else 0)
print("placeholders left:", text.count("截图预留"))
