"""密码处理：加盐 sha256，够本地系统用，不引额外依赖。"""

import hashlib
import os
import secrets


def gen_salt() -> str:
    return secrets.token_hex(8)


def hash_password(raw: str, salt: str) -> str:
    return hashlib.sha256((salt + raw).encode("utf-8")).hexdigest()


def verify_password(raw: str, salt: str, hashed: str) -> bool:
    # 常量比较防时序侧信道，普通场景直接比也行，这里顺手做了
    return secrets.compare_digest(hash_password(raw, salt), hashed)


def gen_token() -> str:
    return secrets.token_urlsafe(32)


def mask_account(account: str) -> str:
    """账号脱敏展示：前 2 位 + *** + 后 2 位。"""
    if len(account) <= 4:
        return account[:1] + "***"
    return account[:2] + "***" + account[-2:]
