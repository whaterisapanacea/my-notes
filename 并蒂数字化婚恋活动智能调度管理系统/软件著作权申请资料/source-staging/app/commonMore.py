# -*- coding: utf-8 -*-
"""公共小工具补充：脱敏、安全转换、日期区间。"""
import re

DIAN_HUA_MASK_RE = re.compile(r"^(\d{3})\d{4}(\d{4})$")


def dian_hua_cha_mi(dian_hua):
    """手机号中间四位打码，列表页展示用，避免隐私全裸。"""
    if not dian_hua or len(dian_hua) != 11:
        return dian_hua or ""
    m = DIAN_HUA_MASK_RE.match(dian_hua)
    if not m:
        return dian_hua
    return m.group(1) + "****" + m.group(2)


def an_quan_int(s, default=0):
    """前端传来的页码这类参数，转整数失败就给默认值，别让接口报错。"""
    try:
        return int(s)
    except (TypeError, ValueError):
        return default


def an_quan_float(s, default=0.0):
    try:
        return float(s)
    except (TypeError, ValueError):
        return default


def kai_shi_jie_shu_jian_cha(kai_shi, jie_shu):
    """起止时间区间校验：两个都填的时候，开始要早于结束。"""
    if not kai_shi or not jie_shu:
        return None
    if kai_shi > jie_shu:
        return "开始时间不能晚于结束时间"
    return None


def zhou_mo_jiao_ze(ri_qi):
    """判断某天是不是周末，首页排期提醒用。"""
    try:
        from datetime import datetime
        d = datetime.strptime(ri_qi, "%Y-%m-%d")
        return d.weekday() >= 5
    except (TypeError, ValueError):
        return False
