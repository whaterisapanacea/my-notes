# -*- coding: utf-8 -*-
import re, io, os, shutil

base = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料"
user_dir = os.path.join(base, "用户截图")
shot_dir = os.path.join(base, "截图")
md_path = os.path.join(base, "草稿", "操作手册.md")

for name in ["index.png", "jiazhang.png", "student.png", "teacher.png",
             "xuesheng-qingkuang.png", "xuesheng-guanli.png"]:
    shutil.copy2(os.path.join(user_dir, name), os.path.join(shot_dir, name))

with io.open(md_path, "r", encoding="utf-8") as f:
    lines = f.read().split("\n")

CN = "零一二三四五六七八九十"
def cn_num(n):
    if n <= 10:
        return CN[n]
    if n < 20:
        return "十" + CN[n - 10]
    return CN[n // 10] + "十" + (CN[n % 10] if n % 10 else "")

group_map = {
    "我的课程": "**（一）学生端功能模块**",
    "作业任务": "**（二）老师端功能模块**",
    "家长旁看": "**（三）家长端功能模块**",
}
portal_img = {
    "我的课程": "![学生端“我的学习工作台”门户入口卡片](../截图/student.png)",
    "作业任务": "![老师端“教学管理”门户入口卡片](../截图/teacher.png)",
}

# 第一遍：提升自定章节、插入分组标题与门户截图
new_lines = []
in_ch7 = False
for line in lines:
    s = line.strip()
    if s.startswith("## 七、功能说明"):
        in_ch7 = True
        new_lines.append(line)
        new_lines.append("")
        new_lines.append("功能说明按学生、老师、家长三个使用角度组织：首页提供三个入口卡片，学生端是我的学习工作台，老师端是教学管理，家长端是旁看视角；各功能页顶部导航条统一为“首页 | 学生端 | 老师端 | 家长端”，当前角度高亮。")
        new_lines.append("")
        new_lines.append("![首页三个入口卡片](../截图/index.png)")
        new_lines.append("")
        continue
    if s.startswith("## 八、常见问题解答"):
        in_ch7 = False
        new_lines.append(line)
        continue
    m = re.match(r"^### (\d+)\.(指标与口径|数据存放与隐私|典型使用流程)$", s)
    if m and in_ch7:
        new_lines.append("## SELF@@" + m.group(2))
        continue
    m2 = re.match(r"^### (\d+)\.(.+)$", s)
    if m2 and in_ch7:
        title = m2.group(2).strip()
        if title in group_map:
            prev_is_blank = (not new_lines[-1].strip()) if new_lines else True
            if prev_is_blank or new_lines[-1].startswith("**（"):
                new_lines.append(group_map[title])
                new_lines.append("")
                if title in portal_img:
                    new_lines.append(portal_img[title])
                    new_lines.append("")
        new_lines.append(line)
        continue
    new_lines.append(line)

# 第二遍：重编号章节与图片
out = []
chapter_no = 7
fig_counter = 0
img_pat = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)$")
promoted_idx = 0

for line in new_lines:
    s = line.strip()
    if s.startswith("## SELF@@"):
        promoted_idx += 1
        chapter_no += 1
        out.append(f"## {cn_num(chapter_no)}、{s[len('## SELF@@'):]}")
        out.append("")
        continue
    if s.startswith("## 八、常见问题解答") and promoted_idx > 0:
        chapter_no += 1
        out.append(f"## {cn_num(chapter_no)}、常见问题解答")
        out.append("")
        continue
    m = img_pat.match(s)
    if m:
        fig_counter += 1
        caption, rel = m.group(1), m.group(2)
        if not caption.startswith("图 7-"):
            caption = f"图 7-{fig_counter} {caption}"
        else:
            caption = f"图 7-{fig_counter} " + caption.split(" ", 1)[1]
        out.append(f"![{caption}]({rel})")
        continue
    out.append(line)

text = "\n".join(out)
with io.open(md_path, "w", encoding="utf-8") as f:
    f.write(text)

figs = re.findall(r"!\[图 7-(\d+)", text)
chapters = re.findall(r"^## ([一二三四五六七八九十]+)、(.+)$", text, re.M)
print("renumbered figs:", len(figs), "max:", max(int(x) for x in figs) if figs else 0)
print("chapters:", chapters)
