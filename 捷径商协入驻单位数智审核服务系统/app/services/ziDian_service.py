"""行业、地区字典维护。"""

from app.common.bianHao import now_str
from app.common.validate import check_name
from app.dao import riZhi_dao, ziDian_dao


class BizError(Exception):
    def __init__(self, msg: str):
        self.msg = msg


def _log(user: dict, leixing: str, neiRong: str):
    riZhi_dao.add(leixing, user["xingMing"], user["id"], "", neiRong,
                  now_str())


def lie_hangYe() -> dict:
    items = ziDian_dao.list_hangYe()
    for it in items:
        # 行业页要显示关联单位数，字典没有单独接口，这里顺手带上
        it["guanLianShu"] = ziDian_dao.hangYe_used_count(it["hangYeMingCheng"])
    return {"list": items}


def tian_hangYe(user: dict, data: dict) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护行业字典")
    mingCheng = check_name(data.get("hangYeMingCheng", ""))
    xuHao = int(data.get("xuHao", 99))
    if xuHao < 1 or xuHao > 999:
        raise BizError("排序序号在 1 到 999 之间")
    ziDian_dao.add_hangYe(mingCheng, xuHao,
                          (data.get("beiZhu", "") or "").strip())
    _log(user, "jiaoseguanli", f"新增行业字典：{mingCheng}")
    return {"ok": True}


def gai_hangYe(user: dict, id: int, data: dict) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护行业字典")
    mingCheng = check_name(data.get("hangYeMingCheng", ""))
    ziDian_dao.update_hangYe(id, mingCheng,
                             (data.get("beiZhu", "") or "").strip())
    _log(user, "jiaoseguanli", f"修改行业字典：{mingCheng}")
    return {"ok": True}


def shan_hangYe(user: dict, id: int) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护行业字典")
    mingCheng = ziDian_dao.list_hangYe()
    target = None
    for it in mingCheng:
        if it["id"] == id:
            target = it
            break
    if not target:
        raise BizError("行业不存在")
    if ziDian_dao.hangYe_used_count(target["hangYeMingCheng"]) > 0:
        raise BizError(f"{target['hangYeMingCheng']} 已被档案引用，不能删")
    if ziDian_dao.hangYe_used_count_dengji(
            target["hangYeMingCheng"]) > 0:
        raise BizError(f"{target['hangYeMingCheng']} 已被在办申请引用，不能删")
    ziDian_dao.delete_hangYe(id)
    _log(user, "jiaoseguanli", f"删除行业字典：{target['hangYeMingCheng']}")
    return {"ok": True}


def gai_xuHao(user: dict, id: int, xuHao: int) -> dict:
    """行业字典排序调整。"""
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护行业字典")
    xuHao = int(xuHao)
    if xuHao < 1 or xuHao > 999:
        raise BizError("排序序号在 1 到 999 之间")
    if not ziDian_dao.update_xuHao(id, xuHao):
        raise BizError("行业不存在")
    _log(user, "jiaoseguanli", "", f"调整行业排序：{id} → {xuHao}")
    return {"ok": True}


def lie_diFang() -> dict:
    items = ziDian_dao.list_diFang()
    for it in items:
        it["guanLianShu"] = ziDian_dao.diFang_used_count(it["diFangMingCheng"])
    return {"list": items}


def tian_diFang(user: dict, data: dict) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护地区字典")
    mingCheng = check_name(data.get("diFangMingCheng", ""))
    shengFen = check_name(data.get("shengFen", ""))
    shiXian = check_name(data.get("shiXian", ""))
    xuHao = int(data.get("xuHao", 99))
    ziDian_dao.add_diFang(mingCheng, shengFen, shiXian, xuHao,
                          (data.get("beiZhu", "") or "").strip())
    _log(user, "jiaoseguanli", f"新增地区字典：{mingCheng}")
    return {"ok": True}


def gai_diFang(user: dict, id: int, data: dict) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护地区字典")
    ziDian_dao.update_diFang(
        id,
        check_name(data.get("diFangMingCheng", "")),
        check_name(data.get("shengFen", "")),
        check_name(data.get("shiXian", "")),
        (data.get("beiZhu", "") or "").strip(),
    )
    _log(user, "jiaoseguanli", "修改地区字典")
    return {"ok": True}


def gai_diFang_xuHao(user: dict, id: int, xuHao: int) -> dict:
    """地区字典排序调整。"""
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护地区字典")
    xuHao = int(xuHao)
    if xuHao < 1 or xuHao > 999:
        raise BizError("排序序号在 1 到 999 之间")
    if not ziDian_dao.update_diFang_xuHao(id, xuHao):
        raise BizError("地区不存在")
    _log(user, "jiaoseguanli", "", f"调整地区排序：{id} → {xuHao}")
    return {"ok": True}


def shan_diFang(user: dict, id: int) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护地区字典")
    items = ziDian_dao.list_diFang()
    target = None
    for it in items:
        if it["id"] == id:
            target = it
            break
    if not target:
        raise BizError("地区不存在")
    if ziDian_dao.diFang_used_count(target["diFangMingCheng"]) > 0:
        raise BizError(f"{target['diFangMingCheng']} 已被档案引用，不能删")
    ziDian_dao.delete_diFang(id)
    _log(user, "jiaoseguanli", f"删除地区字典：{target['diFangMingCheng']}")
    return {"ok": True}
