"""信息变更申请与审批业务。"""

from app.common.bianHao import gen_bianGengBianHao, now_str
from app.common.pagination import norm_page, norm_text
from app.dao import bianGeng_dao, dangAn_dao, riZhi_dao

# 档案上允许发起变更的字段：档案列名 -> 下拉框显示的字段名
BIANGENG_FIELDS = {
    "danWeiMingCheng": "单位名称",
    "hangYe": "行业",
    "guiShuDi": "归属地",
    "lianXiRen": "联系人",
    "lianXiDianHua": "联系电话",
    "youXiang": "邮箱",
    "danWeiJieShao": "单位简介",
}


class BizError(Exception):
    def __init__(self, msg: str):
        self.msg = msg


def _log(user: dict, leixing: str, bianHao: str, neiRong: str):
    riZhi_dao.add(leixing, user["xingMing"], user["id"], bianHao,
                  neiRong, now_str())


def qi_ying(user: dict, dangAn_id: int, ziDuan: str,
            xinZhi: str, yuanYin: str) -> dict:
    da = dangAn_dao.get_dangAn(dangAn_id)
    if not da:
        raise BizError("档案不存在")
    if da["zhuangTai"] != "yiRuCun":
        raise BizError("已停用的档案不能再变更")
    if ziDuan not in BIANGENG_FIELDS:
        raise BizError("变更字段不支持")
    # 同一档案同一字段已有待审批的变更单，别重复发起
    pending = bianGeng_dao.list_bianGeng(mingCheng="", zhuangTai="daiShenHe",
                                        ye=1, da_xiao=100)
    for item in pending["list"]:
        if item["dangAnId"] == dangAn_id \
                and item["bianGengZiDuan"] == BIANGENG_FIELDS[ziDuan]:
            raise BizError("这个字段已有待审批的变更单，等审完再发起")
    xinZhi = (xinZhi or "").strip()
    if not xinZhi:
        raise BizError("新值不能为空")
    yuanYin = (yuanYin or "").strip()
    if not yuanYin:
        raise BizError("变更原因必填")
    if len(yuanYin) > 200:
        raise BizError("变更原因最多 200 字")
    if xinZhi == str(da[ziDuan] or ""):
        raise BizError("新值和旧值一样，就不用变更了")

    bianHao = gen_bianGengBianHao()
    bg_id = bianGeng_dao.add_bianGeng({
        "bianGengBianHao": bianHao, "dangAnId": dangAn_id,
        "danWeiMingCheng": da["danWeiMingCheng"],
        "bianGengZiDuan": BIANGENG_FIELDS[ziDuan],
        "jiuZhi": str(da[ziDuan] or ""), "xinZhi": xinZhi,
        "bianGengYuanYin": yuanYin, "zhuangTai": "daiShenHe",
        "tiJiaoRen": user["xingMing"], "tiJiaoShiJian": now_str(),
    })
    _log(user, "chuangjianbiangeng", bianHao,
         f"{da['danWeiMingCheng']} 申请变更{BIANGENG_FIELDS[ziDuan]}")
    return {"id": bg_id, "bianGengBianHao": bianHao}


def xin_xi(user: dict, id: int) -> dict:
    """变更单详情：变更内容 + 档案当前值 + 审批记录。"""
    bg = bianGeng_dao.get_bianGeng(id)
    if not bg:
        raise BizError("变更单不存在")
    da = dangAn_dao.get_dangAn(bg["dangAnId"])
    if not da:
        raise BizError("关联档案不存在")
    return {"bianGeng": bg, "dangAn": da}


def query_list(user: dict, params: dict) -> dict:
    ye, da_xiao = norm_page(params.get("ye", 1), params.get("daXiao", 10))
    items = bianGeng_dao.list_bianGeng(
        mingCheng=norm_text(params.get("mingCheng", ""), 60),
        zhuangTai=params.get("zhuangTai", ""),
        dangAnId=params.get("dangAnId", 0),
        ye=ye,
        da_xiao=da_xiao,
    )
    # 按档案筛选时补档案名，方便前端展示
    if params.get("dangAnId"):
        from app.dao.dangAn_dao import get_dangAn
        da = get_dangAn(int(params["dangAnId"]))
        for it in items["list"]:
            it["dangAnBianHao"] = da["dangAnBianHao"] if da else ""
    return items


def shen_he(user: dict, bianGeng_id: int, jieGuo: str,
            yiJian: str) -> dict:
    bg = bianGeng_dao.get_bianGeng(bianGeng_id)
    if not bg:
        raise BizError("变更单不存在")
    if bg["zhuangTai"] != "daiShenHe":
        raise BizError("这个变更单已经审过了")
    yiJian = (yiJian or "").strip()
    if not yiJian:
        raise BizError("审批意见必填")
    if jieGuo not in ("tongguo", "bohui"):
        raise BizError("审批结果只能是通过或驳回")

    if jieGuo == "tongguo":
        ok = bianGeng_dao.update_bianGeng(bianGeng_id, "yiTongGuo",
                                          user["xingMing"], now_str())
        if not ok:
            raise BizError("审批失败，变更单可能已被处理")
        _apply_change(bg)
    else:
        bianGeng_dao.update_bianGeng(bianGeng_id, "yiBoHui",
                                     user["xingMing"], now_str())

    _log(user, "biangengshenhe", bg["bianGengBianHao"],
         f"变更单{'通过' if jieGuo == 'tongguo' else '驳回'}："
         f"{bg['danWeiMingCheng']} 的{bg['bianGengZiDuan']}")
    return {"ok": True,
            "zhuangTai": "yiTongGuo" if jieGuo == "tongguo"
            else "yiBoHui"}


def _apply_change(bg: dict) -> None:
    """通过后把新值写回档案，只改变更的那一列，其余字段不动。"""
    ziDuan = None
    for key, label in BIANGENG_FIELDS.items():
        if label == bg["bianGengZiDuan"]:
            ziDuan = key
            break
    if not ziDuan:
        return
    dao_data = {
        "danWeiMingCheng": None,
        "daima": None,
        "zhuTiLeiXing": None,
        "hangYe": None,
        "guiShuDi": None,
        "lianXiRen": None,
        "lianXiDianHua": None,
        "youXiang": None,
        "danWeiJieShao": None,
    }
    dao_data[ziDuan] = bg["xinZhi"]
    dangAn_dao.update_dangAn_fields(bg["dangAnId"], dao_data)
