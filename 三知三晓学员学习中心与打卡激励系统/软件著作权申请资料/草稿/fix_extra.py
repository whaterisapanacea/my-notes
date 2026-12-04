# -*- coding: utf-8 -*-
import json, io

path = r"D:\Desktop\软著\三知三晓学员学习中心与打卡激励系统\软件著作权申请资料\草稿\业务理解.json"
with io.open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

for sec in data.get("manual_extra_sections", []):
    sec["paragraphs"] = [
        p.replace("激励闭环随之运转", "激励机制随之运转") if isinstance(p, str) else p
        for p in sec.get("paragraphs", [])
    ]

with io.open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("extra sections fixed")
