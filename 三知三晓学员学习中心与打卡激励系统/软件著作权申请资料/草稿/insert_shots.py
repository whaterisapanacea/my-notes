# -*- coding: utf-8 -*-
import re, io, shutil, os

base = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料"
user_dir = os.path.join(base, "用户截图")
shot_dir = os.path.join(base, "截图")
os.makedirs(shot_dir, exist_ok=True)

# 页面文件名 -> 模块标题（手册章节标题）
module_of = {
    "index": "首页", "kecheng": "我的课程", "kebiao": "我的课表", "rangxing": "上课提醒",
    "zuoye": "作业任务", "lianxi": "练习记录", "jihua": "学习计划", "shichang": "学习时长",
    "mubiao": "阶段目标", "qiandao": "每日签到", "buqian": "补签卡", "jiangli": "签到奖励",
    "jifen": "积分账户", "chengzhang": "成长值等级", "xiangzhang": "勋章体系",
    "shangcheng": "兑换商城", "duihuan": "兑换记录", "jiazhang": "家长旁看",
    "baogao": "学习报告", "haibao": "成果海报", "zhuli": "好友助力", "xuesheng": "学员管理",
}

# 复制用户截图到 截图/（保持文件名）
for name in os.listdir(user_dir):
    if name.lower().endswith(".png"):
        shutil.copy2(os.path.join(user_dir, name), os.path.join(shot_dir, name))

md_path = os.path.join(base, "草稿", "操作手册.md")
with io.open(md_path, "r", encoding="utf-8") as f:
    text = f.read()

# 统计占位
placeholders = re.findall(r"【(图 7-\d+) 截图预留：([^】]+)】", text)
print("placeholders:", len(placeholders))

# 按章节标题匹配截图：找到每个模块小节标题，再替换其后的占位
lines = text.split("\n")
current_module = None
used = set()
out = []
pat = re.compile(r"^### (\d+)\.(.+)$")
img_pat = re.compile(r"【(图 7-\d+) 截图预留：([^】]+)】")

for line in lines:
    m = pat.match(line.strip())
    if m:
        current_module = m.group(2).strip()
    im = img_pat.search(line)
    if im:
        fig, desc = im.group(1), im.group(2)
        shot = None
        for fname, mod in module_of.items():
            if mod == current_module:
                shot = fname + ".png"
                break
        if shot and shot not in used:
            used.add(shot)
            alt = f"{fig} {desc}"
            line = img_pat.sub("", line)
            line = line + "\n![" + alt + "](../截图/" + shot + ")"
        else:
            print("NO SHOT for", current_module, fig)
    out.append(line)

text = "\n".join(out)
with io.open(md_path, "w", encoding="utf-8") as f:
    f.write(text)

print("inserted:", len(used))
