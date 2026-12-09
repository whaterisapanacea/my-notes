import hashlib
import re
from datetime import datetime

from fastapi import HTTPException

SALT = "jiejie-salt"
PHONE_RE = re.compile(r"^1[3-9]\d{9}$")
EMAIL_RE = re.compile(r"^[\w.-]+@[\w.-]+\.\w+$")
NAME_RE = re.compile(r"^[\u4e00-\u9fa5A-Za-z0-9]{1,60}$")


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today_str():
    return datetime.now().strftime("%Y-%m-%d")


def date_part(value):
    # "2026-12-20 09:00" -> "2026-12-20"，拿不到就原样返回
    return (value or "")[:10]


def time_part(value):
    return (value or "")[11:16]


def hash_password(raw):
    return hashlib.sha256((raw + SALT).encode("utf-8")).hexdigest()


def check_password(raw, hashed):
    return hash_password(raw) == hashed


def is_phone(value):
    return bool(PHONE_RE.match(value or ""))


def is_email(value):
    return bool(EMAIL_RE.match(value or ""))


def is_name(value):
    # 姓名、单位这类字段：中文、字母、数字，1-60 字
    return bool(NAME_RE.match(value or ""))


def check_page(ye, da_xiao):
    # 分页参数不合法就退回第一页每页十条，别让前端传个0把库查崩
    try:
        ye = int(ye)
    except (TypeError, ValueError):
        ye = 1
    try:
        da_xiao = int(da_xiao)
    except (TypeError, ValueError):
        da_xiao = 10
    if ye < 1:
        ye = 1
    if da_xiao < 1 or da_xiao > 200:
        da_xiao = 10
    return ye, da_xiao


def offset(ye, da_xiao):
    return (ye - 1) * da_xiao


def bad_request(msg):
    raise HTTPException(status_code=400, detail=msg)


def not_found(msg):
    raise HTTPException(status_code=404, detail=msg)


def conflict(msg):
    raise HTTPException(status_code=409, detail=msg)


def forbidden(msg):
    raise HTTPException(status_code=403, detail=msg)


def need_fields(data, *names):
    for name in names:
        value = (data.get(name) or "").strip() if isinstance(data, dict) \
            else getattr(data, name, None)
        if value is None or str(value).strip() == "":
            bad_request("「%s」不能为空" % name)


def pick(data, name, default=""):
    # 从 dict 或模型里取值，顺手去空格
    value = data.get(name, default) if isinstance(data, dict) \
        else getattr(data, name, default)
    return str(value).strip() if value else default


def clip(value, limit):
    # 超长截断，别让页面被一行几百字的活动简介撑破
    value = (value or "").strip()
    return value[:limit]
