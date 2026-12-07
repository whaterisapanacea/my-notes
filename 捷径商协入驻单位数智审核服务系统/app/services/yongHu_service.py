"""账号与角色管理。"""

import re

from app.common.bianHao import now_str
from app.common.password import gen_salt, hash_password, verify_password
from app.common.pagination import norm_page, norm_text
from app.common.validate import check_name
from app.dao import riZhi_dao, session_dao, user_dao

JIAO_SE = ("admin", "reviewer", "applicant")
JIAO_SE_NAME = {"admin": "管理员", "reviewer": "审核员",
                "applicant": "申请人"}

# 常见弱口令，新增与重置密码时统一拦截
WEAK_PASSWORDS = ("123456", "12345678", "87654321", "password",
                  "admin123", "abc12345", "qwerty123", "111111")


def _check_mi_ma(miMa: str) -> None:
    miMa = (miMa or "").strip()
    if len(miMa) < 6:
        raise BizError("密码至少 6 位")
    if len(miMa) > 32:
        raise BizError("密码最多 32 位")
    if miMa.lower() in WEAK_PASSWORDS:
        raise BizError("这个密码太常见，换一个")


class BizError(Exception):
    def __init__(self, msg: str):
        self.msg = msg


def _log(user: dict, leixing: str, neiRong: str):
    riZhi_dao.add(leixing, user["xingMing"], user["id"], "", neiRong,
                  now_str())


def lie_jiaoSe() -> dict:
    return {"list": [{"value": k, "label": v}
                     for k, v in JIAO_SE_NAME.items()]}


def lie_yongHu(params: dict) -> dict:
    ye, da_xiao = norm_page(params.get("ye", 1), params.get("daXiao", 10))
    return user_dao.list_users(
        account=norm_text(params.get("account", ""), 20),
        xingMing=norm_text(params.get("xingMing", ""), 30),
        jiaoSe=params.get("jiaoSe", ""),
        zhuangTai=params.get("zhuangTai", ""),
        ye=ye,
        da_xiao=da_xiao,
    )


def add_yongHu(user: dict, data: dict) -> dict:
    account = (data.get("account", "") or "").strip()
    if not account:
        raise BizError("账号必填")
    if len(account) < 3:
        raise BizError("账号至少 3 位")
    if len(account) > 20:
        raise BizError("账号最多 20 位")
    if not re.match(r"^[A-Za-z][A-Za-z0-9_]{2,19}$", account):
        raise BizError("账号需字母开头，仅含字母数字下划线，3-20 位")
    miMa = data.get("miMa", "") or ""
    _check_mi_ma(miMa)
    xingMing = check_name(data.get("xingMing", ""))
    jiaoSe = data.get("jiaoSe", "")
    if jiaoSe not in JIAO_SE:
        raise BizError("角色不对")
    if user_dao.get_by_account(account):
        raise BizError("账号已存在")

    user_id = _add_user_with_salt(account, miMa, xingMing, jiaoSe)
    _log(user, "yonghuguanli",
         f"新增账号 {account}（{JIAO_SE_NAME[jiaoSe]}）")
    return {"id": user_id, "account": account}


def _add_user_with_salt(account: str, miMa: str, xingMing: str,
                        jiaoSe: str) -> int:
    salt = gen_salt()
    return user_dao.add_user(account, hash_password(miMa, salt), salt,
                            xingMing, jiaoSe, now_str())


def gai_yongHu(user: dict, id: int, data: dict) -> dict:
    target = user_dao.get_by_id(id)
    if not target:
        raise BizError("账号不存在")
    if user["id"] == id:
        raise BizError("不能改自己的账号，密码请用修改密码功能")
    xingMing = check_name(data.get("xingMing", ""))
    jiaoSe = data.get("jiaoSe", "")
    if jiaoSe not in JIAO_SE:
        raise BizError("角色不对")
    zhuangTai = int(data.get("zhuangTai", 1))
    if zhuangTai not in (0, 1):
        raise BizError("状态值不对")
    # 账号格式：字母开头，字母数字下划线，3-20 位
    account = (data.get("account") or target["account"]).strip()
    if account != target["account"]:
        if not re.match(r"^[A-Za-z][A-Za-z0-9_]{2,19}$", account):
            raise BizError("账号需字母开头，仅含字母数字下划线，3-20 位")
        if user_dao.get_by_account(account):
            raise BizError("账号已存在")
    # 最后一个管理员不能被停用或降级
    if target["jiaoSe"] == "admin" and jiaoSe != "admin" \
            and zhuangTai == 0 \
            and user_dao.count_by_role("admin") <= 1:
        raise BizError("系统至少保留一个管理员")

    user_dao.update_user(id, xingMing, jiaoSe, zhuangTai)
    if data.get("account"):
        user_dao.update_account(id, account)
    if data.get("miMa"):
        miMa = data["miMa"]
        _check_mi_ma(miMa)
        # 新密码不能和原密码一样
        full = user_dao.get_by_id(id)
        if full and verify_password(miMa, full["miMaSalt"], full["miMa"]):
            raise BizError("新密码不能和原密码相同")
        salt = gen_salt()
        user_dao.update_password(id, hash_password(miMa, salt), salt)
    _log(user, "yonghuguanli",
         f"修改账号 {target['account']}（{JIAO_SE_NAME[jiaoSe]}）")
    return {"ok": True}


def chong_zhi_miMa(user: dict, id: int, newMiMa: str) -> dict:
    """管理员重置他人密码，重置后该账号所有会话失效。"""
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能重置密码")
    if user["id"] == id:
        raise BizError("自己的密码请用修改密码功能")
    target = user_dao.get_by_id(id)
    if not target:
        raise BizError("账号不存在")
    _check_mi_ma(newMiMa)
    salt = gen_salt()
    if not user_dao.update_password(id, hash_password(newMiMa, salt), salt):
        raise BizError("重置失败")
    session_dao.delete_by_user(id)
    _log(user, "yonghuguanli",
         f"重置账号 {target['account']} 的登录密码")
    return {"ok": True}


def shan_yongHu(user: dict, id: int) -> dict:
    if user["id"] == id:
        raise BizError("不能删自己")
    target = user_dao.get_by_id(id)
    if not target:
        raise BizError("账号不存在")
    if target["jiaoSe"] == "admin" \
            and user_dao.count_by_role("admin") <= 1:
        raise BizError("系统至少保留一个管理员")
    user_dao.delete_user(id)
    _log(user, "yonghuguanli", f"删除账号 {target['account']}")
    return {"ok": True}
