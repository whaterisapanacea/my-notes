from app.common.helpers import now_str


def mask_phone(phone):
    # 手机号中间四位打码，展示给外人时用
    phone = phone or ""
    if len(phone) < 11:
        return phone
    return phone[:3] + "****" + phone[7:]


def size_text(size):
    size = size or 0
    if size < 1024:
        return "%d B" % size
    if size < 1024 * 1024:
        return "%.1f KB" % (size / 1024.0)
    return "%.1f MB" % (size / 1024.0 / 1024.0)


def percent(part, whole):
    if not whole:
        return 0
    return round(part * 100.0 / whole)


def rate_text(part, whole):
    return "%d%%" % percent(part, whole)


def empty_text(value, default="—"):
    value = (value or "").strip()
    return value if value else default


def status_text(status, mapping):
    # 状态码转中文文案的兜底，没匹配到就原样返回
    return mapping.get(status, status)


def join_time(value):
    # 库里存 "YYYY-MM-DD HH:MM:SS"，页面展示截断到分钟
    value = value or ""
    return value[:16] if len(value) >= 16 else value
