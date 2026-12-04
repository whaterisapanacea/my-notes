# -*- coding: utf-8 -*-
import re, io

path = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料\草稿\操作手册.md"
with io.open(path, "r", encoding="utf-8") as f:
    text = f.read()

# 1) 合并「一、编写目的」+「二、软件的开发背景」→「一、编写目的与开发背景」
text = text.replace("## 一、编写目的\n", "## 一、编写目的与开发背景\n", 1)
text = text.replace("## 二、软件的开发背景\n", "", 1)

# 2) 其余章节重编号（单字章节号）
renum = [
    ("## 三、软件简介", "## 二、软件简介"),
    ("## 四、开发环境", "## 三、开发环境"),
    ("## 五、运行环境", "## 四、运行环境"),
    ("## 六、系统架构", "## 五、系统架构"),
    ("## 七、功能说明", "## 六、功能说明"),
    ("## 八、指标与口径", "## 七、指标与口径"),
    ("## 九、数据存放与隐私", "## 八、数据存放与隐私"),
    ("## 十、典型使用流程", "## 九、典型使用流程"),
    ("## 十一、常见问题解答", "## 十、常见问题解答"),
]
for old, new in renum:
    assert old in text, old
    text = text.replace(old, new, 1)

with io.open(path, "w", encoding="utf-8") as f:
    f.write(text)

chapters = re.findall(r"^## ([一二三四五六七八九十]+)、(.+)$", text, re.M)
print("chapters:", chapters)
print("leftover 十一:", text.count("十一、"))
