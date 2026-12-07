"""多级审核业务：待办、审核提交、流程环节配置。"""

from app.common.bianHao import now_str
from app.common.validate import check_name
from app.dao import (caiLiao_qingDan_dao, dengji_dao, riZhi_dao,
                     shenHe_dao, user_dao, ziDian_dao)
from app.services.dangAn_service import create_dangAn_from_dengji


class BizError(Exception):
    def __init__(self, msg: str):
        self.msg = msg


def _log(user: dict, leixing: str, bianHao: str, neiRong: str):
    riZhi_dao.add(leixing, user["xingMing"], user["id"], bianHao,
                  neiRong, now_str())


def dai_ban(user: dict) -> dict:
    """审核员看指派给自己的环节待办，管理员看全部待办。"""
    items = shenHe_dao.daiBan_list(user["id"], user["jiaoSe"] == "admin")
    return {"list": items, "count": len(items)}


def peizhi_liuCheng(user: dict, xuHao: int, huanJie: str,
                   shenHeRenId, beiZhu: str = "") -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能配置审核流程")
    xuHao = int(xuHao)
    huanJie = check_name(huanJie)
    if xuHao < 1 or xuHao > 10:
        raise BizError("环节序号在 1 到 10 之间")
    # 指定了审核员就得是审核员角色，别把流程配死给申请人
    if shenHeRenId:
        try:
            shenHeRenId = int(shenHeRenId)
        except (TypeError, ValueError):
            raise BizError("审核员账号不对")
        ren = user_dao.get_by_id(shenHeRenId)
        if not ren:
            raise BizError("指定的审核员不存在")
        if ren["jiaoSe"] != "reviewer" or ren["zhuangTai"] != 1:
            raise BizError("只能指派启用状态的审核员")
    shenHe_dao.save_liuCheng(xuHao, huanJie, shenHeRenId, beiZhu)
    _log(user, "peizhipeiliu", "",
         f"配置审核流程第 {xuHao} 环节：{huanJie}")
    return {"ok": True}


def shan_chu_liuCheng(user: dict, xuHao: int) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能改审核流程")
    if shenHe_dao.jieDuan_in_use(int(xuHao)):
        raise BizError("这个环节正被在办申请引用，不能删")
    shenHe_dao.delete_liuCheng(int(xuHao))
    _log(user, "shanuchuliu", "",
         f"删除审核流程第 {xuHao} 环节")
    return {"ok": True}


def lie_liuCheng(user: dict) -> dict:
    items = shenHe_dao.list_liuCheng()
    # 环节上配的审核员 id 换成姓名，前端直接显示
    for it in items:
        if it.get("shenHeRenId"):
            u = user_dao.get_by_id(it["shenHeRenId"])
            it["shenHeRenId"] = u["xingMing"] if u else ""
            if u and u["jiaoSe"] != "reviewer":
                # 配置时选了非审核员账号，提示前端但保留数据
                it["renWarn"] = "该账号不是审核员角色"
        else:
            it["shenHeRenId"] = ""
    return {"list": items}


def lie_jieDuan(user: dict, dengji_id: int) -> dict:
    """某申请的审核记录，按环节顺序。"""
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能看自己的申请")
    items = shenHe_dao.list_jieDuan(dengji_id)
    for it in items:
        it["jieGuoName"] = ("通过" if it["jieGuo"] == "tongguo"
                            else "驳回")
    return {"list": items}


def tui_hui(user: dict, dengji_id: int) -> dict:
    """复审/终审发现问题时退回上一环节重审。"""
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if dan["zhuangTai"] != "shenHeZhong":
        raise BizError("这个申请不在审核中")
    if dan["shenHeJieDuan"] <= 1:
        raise BizError("初审环节没有上一环节可退")
    huanJie = shenHe_dao.get_jieDuan_by_xuHao(dan["shenHeJieDuan"])
    if user["jiaoSe"] == "reviewer" \
            and huanJie["shenHeRenId"] != user["id"]:
        raise BizError("这个环节不是指派给你的")

    prev = dan["shenHeJieDuan"] - 1
    shenHe_dao.add_jieDuan(dengji_id, dan["shenHeJieDuan"],
                           huanJie["huanJieMingCheng"],
                           user["xingMing"], user["id"],
                           "退回重审", "tonguo_hui", "", now_str())
    dengji_dao.update_dengji_jieduan(dengji_id, prev)
    _log(user, "tuihui", dan["danHao"],
         f"{huanJie['huanJieMingCheng']}退回，退回第 {prev} 环节重审")
    return {"ok": True, "tuihuiJieDuan": prev}


def lie_jieDuan_by_reviewer(user: dict) -> dict:
    """审核员审过的记录，按时间倒序。"""
    items = shenHe_dao.list_jieDuan_by_reviewer(user["id"])
    for it in items:
        if it["jieGuo"] == "tonguo_hui":
            it["jieGuoName"] = "退回"
        else:
            it["jieGuoName"] = ("通过" if it["jieGuo"] == "tongguo"
                                else "驳回")
    return {"list": items}


def ti_jiao(user: dict, dengji_id: int, yiJian: str,
            jieGuo: str, boHuiYuanYin: str = "") -> dict:
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    # 首审可以从待审核直接接办，其余环节必须在审核中
    if dan["zhuangTai"] not in ("daiShenHe", "shenHeZhong"):
        raise BizError("这个申请不在审核中")
    yiJian = (yiJian or "").strip()
    if not yiJian:
        raise BizError("审核意见必填")
    if len(yiJian) > 300:
        raise BizError("审核意见最多 300 字")
    if jieGuo not in ("tongguo", "bohui"):
        raise BizError("审核结果只能是通过或驳回")
    if jieGuo == "bohui" and not (boHuiYuanYin or "").strip():
        raise BizError("驳回必须写原因")

    # 审核员只能审指派给自己的环节，管理员不受限
    huanJie = shenHe_dao.get_jieDuan_by_xuHao(dan["shenHeJieDuan"])
    if not huanJie:
        raise BizError("流程配置有问题，联系管理员")
    if user["jiaoSe"] == "reviewer" \
            and huanJie["shenHeRenId"] != user["id"]:
        raise BizError("这个环节不是指派给你的")

    huanJieName = huanJie["huanJieMingCheng"]
    # 最后环节通过要归档，归档前按材料清单核对必传材料
    next_jieDuan = shenHe_dao.get_next_jieDuan(dan["shenHeJieDuan"])
    if jieGuo == "tongguo" and not next_jieDuan:
        missing = caiLiao_qingDan_dao.missing_required(
            dengji_id, dan["zhuTiLeiXing"])
        if missing:
            names = "、".join(m["leiXingMingCheng"] for m in missing)
            raise BizError(f"归档前材料不齐，缺少必传材料：{names}")
    shenHe_dao.add_jieDuan(dengji_id, dan["shenHeJieDuan"], huanJieName,
                           user["xingMing"], user["id"], yiJian,
                           jieGuo, boHuiYuanYin, now_str())

    if jieGuo == "bohui":
        dengji_dao.update_dengji_status(dengji_id, "yiBoHui")
        _log(user, "bohui", dan["danHao"],
             f"{huanJieName}驳回：{boHuiYuanYin}")
        return {"ok": True, "zhuangTai": "yiBoHui"}

    # 通过：首审先把申请置为审核中，还有下一环节就流转
    if dan["zhuangTai"] == "daiShenHe":
        dengji_dao.update_dengji_status(dengji_id, "shenHeZhong")
    if next_jieDuan and next_jieDuan["xuHao"] > dan["shenHeJieDuan"]:
        dengji_dao.update_dengji_status(dengji_id, "shenHeZhong")
        dengji_dao.update_dengji_jieduan(dengji_id,
                                        next_jieDuan["xuHao"])
        _log(user, "tongguohuan", dan["danHao"],
             f"{huanJieName}通过，流转到 {next_jieDuan['huanJieMingCheng']}")
        return {"ok": True, "zhuangTai": "shenHeZhong",
                "xiayiHuanJie": next_jieDuan["huanJieMingCheng"]}

    # 最后一个环节通过，自动建档案归档
    zhuangTai = dengji_dao.update_dengji_status(dengji_id, "yiTongGuo")
    dangAn = create_dangAn_from_dengji(dan)
    _log(user, "guidang", dan["danHao"],
         f"终审通过，自动归档为档案 {dangAn['dangAnBianHao']}")
    return {"ok": True, "zhuangTai": "yiTongGuo",
            "dangAnBianHao": dangAn["dangAnBianHao"]}
