"""单位档案库业务：归档、建档、编辑、停用、启用。"""

from app.common.bianHao import gen_dangAnBianHao, now_str
from app.common.pagination import (norm_date_range, norm_page,
                                   norm_text)
from app.common.validate import (check_email, check_name, check_phone,
                                 check_uscc)
from app.dao import (bianGeng_dao, dangAn_dao, dengji_dao,
                     riZhi_dao, ziDian_dao)
from app.services.liShi_service import CAOZUO_LEIXING_NAME as CAOZUO_NAME


class BizError(Exception):
    def __init__(self, msg: str):
        self.msg = msg


def _log(user: dict, leixing: str, bianHao: str, neiRong: str):
    riZhi_dao.add(leixing, user["xingMing"], user["id"], bianHao,
                  neiRong, now_str())


def _in_hangYe(hangYe: str) -> bool:
    return any(h["hangYeMingCheng"] == hangYe
               for h in ziDian_dao.list_hangYe())


def _in_diFang(diFang: str) -> bool:
    return any(d["diFangMingCheng"] == diFang
               for d in ziDian_dao.list_diFang())


def _check_in_dictionaries(hangYe: str, diFang: str) -> None:
    """行业、归属地必须已在字典中，避免自由填写破坏统计口径。"""
    if not _in_hangYe(hangYe):
        raise BizError("行业不在字典里，请联系管理员先在字典中维护")
    if not _in_diFang(diFang):
        raise BizError("归属地不在字典里，请联系管理员先在字典中维护")


def create_dangAn_from_dengji(dan: dict) -> dict:
    """终审通过后自动建档，档案字段直接带申请单内容。"""
    data = {
        "dangAnBianHao": gen_dangAnBianHao(),
        "danWeiMingCheng": dan["danWeiMingCheng"],
        "daima": dan["tongYiSheHuiXinYongDaiMa"],
        "zhuTiLeiXing": dan["zhuTiLeiXing"],
        "hangYe": dan["hangYe"],
        "guiShuDi": dan["guiShuDi"],
        "lianXiRen": dan["lianXiRen"],
        "lianXiDianHua": dan["lianXiDianHua"],
        "youXiang": dan["youXiang"],
        "danWeiJieShao": dan["danWeiJieShao"],
        "zhuangTai": "yiRuCun",
        "guiDangShiJian": now_str(),
        "guanLianDengJiId": dan["id"],
    }
    dangAn_id = dangAn_dao.add_dangAn(data)
    data["id"] = dangAn_id
    dengji_dao.mark_guidang(dan["id"], data["dangAnBianHao"])
    return data


def query_list(user: dict, params: dict) -> dict:
    ye, da_xiao = norm_page(params.get("ye", 1), params.get("daXiao", 10))
    kaishi, jieshu = norm_date_range(params.get("kaishi", ""),
                                     params.get("jieshu", ""))
    return dangAn_dao.list_dangAn(
        mingCheng=norm_text(params.get("mingCheng", ""), 60),
        daima=norm_text(params.get("daima", ""), 18),
        leixing=params.get("leixing", ""),
        hangYe=params.get("hangYe", ""),
        diFang=params.get("diFang", ""),
        zhuangTai=params.get("zhuangTai", ""),
        kaishi=kaishi,
        jieshu=jieshu,
        ye=ye,
        da_xiao=da_xiao,
    )


def xin_jia(user: dict, data: dict) -> dict:
    """直接建档（管理员代录已入驻单位）。"""
    mingCheng = check_name(data.get("danWeiMingCheng", ""))
    daima = check_uscc(data.get("tongYiSheHuiXinYongDaiMa", ""))
    leixing = data.get("zhuTiLeiXing", "")
    if leixing not in ("qiYe", "jiGou"):
        raise BizError("主体类型只能是企业或机构")
    if dangAn_dao.get_by_daima(daima):
        raise BizError("这个统一社会信用代码已有档案")
    hangYe = check_name(data.get("hangYe", ""))
    diFang = check_name(data.get("guiShuDi", ""))
    if not _in_hangYe(hangYe):
        raise BizError("行业不在字典里，请联系管理员先在字典中维护")
    if not _in_diFang(diFang):
        raise BizError("归属地不在字典里，请联系管理员先在字典中维护")
    dianHua = check_phone(data.get("lianXiDianHua", ""))

    bianHao = gen_dangAnBianHao()
    dangAn_id = dangAn_dao.add_dangAn({
        "dangAnBianHao": bianHao, "danWeiMingCheng": mingCheng,
        "daima": daima, "zhuTiLeiXing": leixing,
        "hangYe": hangYe,
        "guiShuDi": diFang,
        "lianXiRen": check_name(data.get("lianXiRen", "")),
        "lianXiDianHua": dianHua,
        "youXiang": check_email(data.get("youXiang", "")),
        "danWeiJieShao": (data.get("danWeiJieShao", "") or "").strip(),
        "zhuangTai": "yiRuCun", "guiDangShiJian": now_str(),
        "guanLianDengJiId": None,
    })
    _log(user, "dangjian", bianHao,
         f"管理员代录建档：{mingCheng}")
    return {"id": dangAn_id, "dangAnBianHao": bianHao}


def gai_dangAn(user: dict, dangAn_id: int, data: dict) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能编辑档案")
    da = dangAn_dao.get_dangAn(dangAn_id)
    if not da:
        raise BizError("档案不存在")
    mingCheng = check_name(data.get("danWeiMingCheng", ""))
    daima = check_uscc(data.get("tongYiSheHuiXinYongDaiMa", ""))
    leixing = data.get("zhuTiLeiXing", "")
    if leixing not in ("qiYe", "jiGou"):
        raise BizError("主体类型只能是企业或机构")
    # 换了信用代码要查重，但允许改成和自己一样的
    if daima != da["tongYiSheHuiXinYongDaiMa"] \
            and dangAn_dao.get_by_daima(daima):
        raise BizError("这个统一社会信用代码已有档案")
    hangYe = check_name(data.get("hangYe", ""))
    diFang = check_name(data.get("guiShuDi", ""))
    if not _in_hangYe(hangYe):
        raise BizError("行业不在字典里，请联系管理员先在字典中维护")
    if not _in_diFang(diFang):
        raise BizError("归属地不在字典里，请联系管理员先在字典中维护")

    dangAn_dao.update_dangAn(dangAn_id, {
        "danWeiMingCheng": mingCheng, "daima": daima,
        "zhuTiLeiXing": leixing,
        "hangYe": check_name(data.get("hangYe", "")),
        "guiShuDi": check_name(data.get("guiShuDi", "")),
        "lianXiRen": check_name(data.get("lianXiRen", "")),
        "lianXiDianHua": check_phone(data.get("lianXiDianHua", "")),
        "youXiang": check_email(data.get("youXiang", "")),
        "danWeiJieShao": (data.get("danWeiJieShao", "") or "").strip(),
    })
    _log(user, "xiugaidangan", da["dangAnBianHao"],
         f"编辑档案：{mingCheng}")
    return {"ok": True}


def ting_yong(user: dict, dangAn_id: int) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能停用档案")
    da = dangAn_dao.get_dangAn(dangAn_id)
    if not da:
        raise BizError("档案不存在")
    if not dangAn_dao.tingYong_dangAn(dangAn_id):
        raise BizError("只有已入驻的档案能停用")
    _log(user, "tingyong", da["dangAnBianHao"],
         f"停用档案：{da['danWeiMingCheng']}")
    return {"ok": True}


def hui_fu(user: dict, dangAn_id: int) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能启用档案")
    da = dangAn_dao.get_dangAn(dangAn_id)
    if not da:
        raise BizError("档案不存在")
    if not dangAn_dao.huifu_dangAn(dangAn_id):
        raise BizError("只有已停用的档案能启用")
    _log(user, "huifu", da["dangAnBianHao"],
         f"启用档案：{da['danWeiMingCheng']}")
    return {"ok": True}


def shan_chu(user: dict, dangAn_id: int) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能删除档案")
    da = dangAn_dao.get_dangAn(dangAn_id)
    if not da:
        raise BizError("档案不存在")
    if da["zhuangTai"] != "yiTingYong":
        raise BizError("只有已停用的档案能删除，先停用再删")
    dangAn_dao.delete_dangAn(dangAn_id)
    _log(user, "shanchudangan", da["dangAnBianHao"],
         f"删除停用档案：{da['danWeiMingCheng']}")
    return {"ok": True}


def xin_xi(user: dict, dangAn_id: int) -> dict:
    """档案详情：主表 + 关联申请单 + 变更历史 + 操作日志。"""
    da = dangAn_dao.get_dangAn(dangAn_id)
    if not da:
        raise BizError("档案不存在")
    if user["jiaoSe"] == "applicant":
        raise BizError("档案仅管理员与审核员可查看")
    lianGian_dan = dengji_dao.list_dengji(
        mingCheng=da["danWeiMingCheng"], ye=1, da_xiao=10)["list"]
    bianGeng_list = bianGeng_dao.list_bianGeng(
        dangAnId=dangAn_id, ye=1, da_xiao=50)["list"]
    riZhi = riZhi_dao.list_riZhi(
        guanLianBianHao=da["dangAnBianHao"], ye=1, da_xiao=50)
    for item in riZhi["list"]:
        item["caoZuoLeiXingName"] = CAOZUO_NAME.get(
            item["caoZuoLeiXing"], item["caoZuoLeiXing"])
    return {"dangAn": da, "lianGianDengji": lianGian_dan,
            "bianGengList": bianGeng_list, "riZhi": riZhi}
