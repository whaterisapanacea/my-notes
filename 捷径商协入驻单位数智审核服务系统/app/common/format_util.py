"""展示层小工具：金额、日期、脱敏等，各 service 复用。"""

import re

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

MONEY_RE = re.compile(r"^(\d+(?:\.\d{1,2})?)(万元|元|万)?$")


def mask_phone(phone: str) -> str:
    """手机号中间四位打码，日志与展示用。"""
    phone = (phone or "").strip()
    if len(phone) == 11 and phone.isdigit():
        return phone[:3] + "****" + phone[-4:]
    if "-" in phone:
        parts = phone.split("-")
        if len(parts) == 2 and parts[1].isdigit() and len(parts[1]) >= 4:
            head = parts[1][:3]
            tail = parts[1][-2:]
            return f"{parts[0]}-{head}**{tail}"
    return phone


def mask_email(email: str) -> str:
    """邮箱打码：a***@example.com。"""
    email = (email or "").strip()
    if "@" not in email:
        return email
    name, domain = email.split("@", 1)
    if not name:
        return f"**@{domain}"
    shown = name[0] + "***"
    return f"{shown}@{domain}"


def check_money(text: str) -> str:
    """注册资本格式：数字 + 万元/元/万。"""
    text = (text or "").strip()
    if not text:
        raise ValueError("注册资本必填")
    m = MONEY_RE.match(text)
    if not m:
        raise ValueError("注册资本格式不对，应形如 100万元 或 50000元")
    return text


def check_date(text: str, field: str = "日期") -> str:
    """成立日期这类字段：YYYY-MM-DD。"""
    text = (text or "").strip()
    if not text:
        return ""
    if not DATE_RE.match(text):
        raise ValueError(f"{field}格式应为 YYYY-MM-DD")
    return text


def fmt_file_size(size: int) -> str:
    """字节数转人类可读大小。"""
    if size < 1024:
        return f"{size}B"
    if size < 1024 * 1024:
        return f"{round(size / 1024)}KB"
    return f"{round(size / 1024 / 1024, 1)}MB"
