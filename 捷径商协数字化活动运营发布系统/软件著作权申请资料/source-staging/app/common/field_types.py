import re

from datetime import datetime

from app.common.helpers import bad_request

PHONE_RE = re.compile(r"^1[3-9]\d{9}$")
EMAIL_RE = re.compile(r"^[\w.-]+@[\w.-]+\.\w+$")

# 字段类型注册表：模板配置和报名校验都从这里取行为
FIELD_TYPES = {
    "单行文本": {"input": "text", "required_msg": "不能为空"},
    "多行文本": {"input": "textarea", "required_msg": "不能为空"},
    "手机号": {"input": "tel", "required_msg": "手机号不能为空"},
    "邮箱": {"input": "email", "required_msg": "邮箱不能为空"},
    "数字": {"input": "number", "required_msg": "数字不能为空"},
    "单选": {"input": "radio", "required_msg": "还没选"},
}


def validate_by_type(lei_xing, value):
    # 按字段类型校验单个值，返回错误信息，通过时返回空串
    value = (value or "").strip()
    if not value:
        return ""
    if lei_xing == "手机号":
        if not PHONE_RE.match(value):
            return "手机号格式不对"
    elif lei_xing == "邮箱":
        if not EMAIL_RE.match(value):
            return "邮箱格式不对"
    elif lei_xing == "数字":
        try:
            float(value)
        except ValueError:
            return "要填数字"
    return ""


def month_keys(months):
    # 往前数 n 个月的 "YYYY-MM" 列表，跨年自动回绕
    keys = []
    now = datetime.now()
    year, month = now.year, now.month
    for _ in range(months):
        keys.append("%04d-%02d" % (year, month))
        month -= 1
        if month <= 0:
            month = 12
            year -= 1
    return list(reversed(keys))


def date_range_check(start, end):
    # 起止日期格式与先后顺序校验，看板和报表共用
    start_d = _parse_date(start)
    end_d = _parse_date(end)
    if start and not start_d:
        bad_request("开始日期格式不对，填 2026-12-01 这种")
    if end and not end_d:
        bad_request("结束日期格式不对，填 2026-12-31 这种")
    if start_d and end_d and end_d < start_d:
        bad_request("结束日期不能早于开始日期")
    return start, end


def _parse_date(value):
    if not value:
        return None
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return value
    except ValueError:
        return None


def mask_phone(phone):
    # 手机号中间四位打码，日志和对外展示用
    if not phone or len(phone) < 11:
        return phone or ""
    return phone[:3] + "****" + phone[7:]
