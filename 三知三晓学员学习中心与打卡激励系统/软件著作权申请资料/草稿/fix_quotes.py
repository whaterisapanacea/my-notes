# -*- coding: utf-8 -*-
import io

path = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料\草稿\操作手册.md"
with io.open(path, "r", encoding="utf-8") as f:
    text = f.read()

n1 = text.count("「")
n2 = text.count("」")
text = text.replace("「", "\u201c").replace("」", "\u201d")

with io.open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("replaced:", n1, n2)
