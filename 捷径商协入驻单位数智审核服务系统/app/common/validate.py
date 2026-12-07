"""表单校验：信用代码、手机号、邮箱等在各 service 复用。"""

import re

# 统一社会信用代码：18 位，首位为数字，其余为字母或数字
USCC_PATTERN = re.compile(r"^\d[A-Z0-9]{17}$")

MOBILE_PATTERN = re.compile(r"^1[3-9]\d{9}$")

PHONE_PATTERN = re.compile(r"^0\d{2,3}-?\d{7,8}$")

EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")

ALLOWED_WENJIAN_XING = ("pdf", "jpg", "png", "doc", "docx")

MAX_WENJIAN_SIZE = 10 * 1024 * 1024

HUANJIE_NAMES = ("初审", "复审", "终审")

# GB 32100-2015：字符集、校验位字符集（排除 I O S V Z）、各位权重
USCC_CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
USCC_CHECK_CHARS = "0123456789ABCDEFGHJKLMNPQRTUWXY"
USCC_WEIGHTS = (1, 3, 9, 27, 19, 26, 16, 17, 20, 29, 25,
                13, 8, 24, 10, 30, 28)


def check_uscc(code: str) -> str:
    """校验统一社会信用代码：18 位格式 + 校验位，合法返回原值，否则抛 ValueError。"""
    code = (code or "").strip().upper()
    if not USCC_PATTERN.match(code):
        raise ValueError("统一社会信用代码应为 18 位数字或大写字母")
    # 前 17 位按权重加权求和 mod 31，校验位取校验字符集的对应位
    total = 0
    for i in range(17):
        total += USCC_CHARS.index(code[i]) * USCC_WEIGHTS[i]
    expect = USCC_CHECK_CHARS[(31 - total % 31) % 31]
    if code[17] != expect:
        raise ValueError("统一社会信用代码校验位不对，请核对执照上的代码")
    return code


def check_phone(phone: str) -> str:
    phone = (phone or "").strip()
    if not (MOBILE_PATTERN.match(phone) or PHONE_PATTERN.match(phone)):
        raise ValueError("联系电话应为 11 位手机号或区号-座机号")
    return phone


def check_email(email: str) -> str:
    email = (email or "").strip()
    if not email:
        return ""
    if not EMAIL_PATTERN.match(email):
        raise ValueError("邮箱格式不对")
    return email


def check_wenJianXing(xing: str) -> str:
    xing = (xing or "").lower()
    if xing not in ALLOWED_WENJIAN_XING:
        raise ValueError("只支持 pdf、jpg、png、doc、docx 格式的材料")
    return xing


def check_name(name: str) -> str:
    name = (name or "").strip()
    if not name:
        raise ValueError("名称不能为空")
    if len(name) > 60:
        raise ValueError("名称过长，最多 60 个字")
    return name
