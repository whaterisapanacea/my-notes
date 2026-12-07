"""登录、会话与密码相关业务。"""

import time

from app.common.password import (gen_salt, gen_token, hash_password,
                                 verify_password)
from app.common.bianHao import now_str
from app.dao import session_dao, user_dao
from app.dao.riZhi_dao import add as add_rizhi

SESSION_SECONDS = 7 * 24 * 3600

# 登录锁定策略见 app/dao/user_dao.py（5 次锁 30 秒，锁定期内每错一次加 30 秒）
from app.dao.user_dao import LOGIN_LOCK_SECONDS, LOGIN_MAX_FAIL  # noqa: E402
WEAK_PASSWORDS = ("123456", "12345678", "87654321", "password",
                  "admin123", "abc12345", "qwerty123", "111111")


def _check_miMa_strength(miMa: str) -> None:
    """新密码强度：长度 6~32，且不能是常见弱口令。"""
    if len(miMa) < 6:
        raise AuthError("新密码至少 6 位")
    if len(miMa) > 32:
        raise AuthError("新密码最多 32 位")
    if miMa.lower() in WEAK_PASSWORDS:
        raise AuthError("这个密码太常见，换一个")


class AuthError(Exception):
    def __init__(self, msg: str):
        self.msg = msg


def login(account: str, miMa: str) -> dict:
    account = (account or "").strip()
    if not account or not miMa:
        raise AuthError("账号和密码都要填")
    user = user_dao.get_by_account(account)
    if not user:
        # 用户不存在也走一遍哈希，避免通过响应快慢猜账号
        hash_password(miMa, "fixed-salt-for-timing")
        raise AuthError("账号或密码不对")
    if user["zhuangTai"] != 1:
        raise AuthError("这个账号已被停用，找管理员开通")

    # 锁定期内：密码再错一次就加 30 秒，对了也不放行
    now = time.time()
    failCount = user["loginFailCount"] or 0
    lockedUntil = user["loginLockedUntil"] or 0
    if failCount >= LOGIN_MAX_FAIL and lockedUntil > now:
        if not verify_password(miMa, user["miMaSalt"], user["miMa"]):
            # 锁定期内再错：到期时间累加 30 秒
            until = user_dao.extend_lock(user["id"], LOGIN_LOCK_SECONDS)
            raise AuthError(
                f"失败次数太多，账号已临时锁定，请 {int(until - now)} 秒后再试")
        raise AuthError(
            f"账号已临时锁定，请 {int(lockedUntil - now)} 秒后再试")

    # 锁已过期：清零重新计数
    if failCount >= LOGIN_MAX_FAIL and lockedUntil <= now:
        user_dao.reset_fail_count(user["id"])

    if not verify_password(miMa, user["miMaSalt"], user["miMa"]):
        times = user_dao.add_fail_count(user["id"])
        left = LOGIN_MAX_FAIL - times
        if left <= 0:
            raise AuthError(
                f"密码连续错误，账号已临时锁定 {LOGIN_LOCK_SECONDS} 秒")
        raise AuthError(f"账号或密码不对，还剩 {left} 次机会")
    user_dao.reset_fail_count(user["id"])

    token = gen_token()
    # 同一账号只保留一个有效会话，新登录把旧的踢掉
    session_dao.delete_by_user(user["id"])
    session_dao.add(token, user["id"], now_str(),
                    time.time() + SESSION_SECONDS)
    user_dao.update_login_time(user["id"])
    add_rizhi("denglu", user["xingMing"], user["id"], "",
              f"{user['account']} 登录系统", now_str())
    return {
        "token": token,
        "id": user["id"],
        "account": user["account"],
        "xingMing": user["xingMing"],
        "jiaoSe": user["jiaoSe"],
    }


def logout(token: str, user: dict) -> dict:
    sess = session_dao.get_by_token(token)
    if sess:
        session_dao.delete(sess["id"])
    add_rizhi("dengchu", user["xingMing"], user["id"], "",
              f"{user['account']} 退出登录", now_str())
    return {"ok": True}


def userinfo(user: dict) -> dict:
    return {
        "id": user["id"],
        "account": user["account"],
        "xingMing": user["xingMing"],
        "jiaoSe": user["jiaoSe"],
    }


def change_miMa(user: dict, oldMiMa: str, newMiMa: str) -> dict:
    # get_current_user 里没带密码哈希，这里取完整记录再验
    full = user_dao.get_by_id(user["id"])
    if not full:
        raise AuthError("账号不存在")
    if not verify_password(oldMiMa, full["miMaSalt"], full["miMa"]):
        raise AuthError("原密码不对")
    newMiMa = (newMiMa or "").strip()
    _check_miMa_strength(newMiMa)
    salt = gen_salt()
    ok = user_dao.update_password(user["id"],
                                  hash_password(newMiMa, salt), salt)
    if not ok:
        raise AuthError("改密码失败")
    # 改完密码把旧会话全踢掉，强制重新登录
    session_dao.delete_by_user(user["id"])
    add_rizhi("gaimima", user["xingMing"], user["id"], "",
              f"{user['account']} 修改了登录密码", now_str())
    return {"ok": True}
