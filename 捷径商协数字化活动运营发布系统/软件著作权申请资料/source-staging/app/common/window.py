from datetime import datetime, timedelta

from app.services.huodong_service import parse_time


def is_huodong_open(activity):
    # 活动是否正在进行中：已发布且开始时间未过、结束时间未过
    start = parse_time(activity["kaishi_shijian"])
    end = parse_time(activity["jieshu_shijian"])
    now = datetime.now()
    if not start or not end:
        return False
    return start <= now <= end


def can_baoming(activity):
    # 还能不能报名：状态开放、时间没开始、人数没满
    if activity["zhuang_tai"] not in ("已发布", "进行中"):
        return False
    start = parse_time(activity["kaishi_shijian"])
    if start and start <= datetime.now():
        return False
    return True


def days_left(activity):
    # 距离开始的剩余天数，看板倒计时用
    start = parse_time(activity["kaishi_shijian"])
    if not start:
        return None
    return (start - datetime.now()).days


def in_range(value, start="", end=""):
    # 时间范围筛选：value 落在 [start, end] 里
    if start and value < start:
        return False
    if end and value > end + " 23:59":
        return False
    return True


def month_of(value):
    # 按月归组："2026-12-20 09:00" -> "2026-12"
    return (value or "")[:7]


def within_hours(value, hours):
    # value 时间点距现在是否在 hours 小时内
    point = parse_time(value)
    if not point:
        return False
    return datetime.now() - point <= timedelta(hours=hours)
