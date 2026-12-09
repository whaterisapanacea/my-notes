from app.common.helpers import not_found, now_str
from app.dao import canhui_dao, baoming_dao, huodong_dao


def list_page(huodong_id=0, xing_ming="", dan_wei="",
              qian_dao="", ye=1, da_xiao=15):
    if qian_dao and qian_dao not in ("未签到", "已签到", "已作废"):
        from app.common.helpers import bad_request
        bad_request("签到状态取值不对")
    return canhui_dao.list_page(huodong_id, xing_ming, dan_wei,
                                qian_dao, ye, da_xiao)


def signin(huodong_id, phone, he_xiao_ren):
    activity = huodong_dao.find_by_id(huodong_id)
    if not activity:
        not_found("活动不存在")
    if activity["zhuang_tai"] not in ("已发布", "进行中", "已结束"):
        from app.common.helpers import bad_request
        bad_request("活动还没发布，签不了到")
    row = canhui_dao.find_by_phone(huodong_id, phone)
    if not row:
        not_found("台账里没有这个手机号对应的参会人，先核对报名信息")
    row = dict(row)
    if row["qian_dao_zhuang_tai"] == "已签到":
        from app.common.helpers import bad_request
        bad_request("这个人已经签过到了")
    if row["qian_dao_zhuang_tai"] == "已作废":
        from app.common.helpers import bad_request
        bad_request("这条台账记录已作废")
    canhui_dao.signin(row["id"], he_xiao_ren or "现场登记",
                       now_str())
    return {"msg": "签到成功"}


def unsignin(canhui_id):
    row = canhui_dao.find_by_id(canhui_id)
    if not row:
        not_found("台账记录不存在")
    if row["qian_dao_zhuang_tai"] != "已签到":
        from app.common.helpers import bad_request
        bad_request("这条记录还没签到，不用撤销")
    canhui_dao.unsignin(canhui_id)
    return {"msg": "签到已撤销"}


def void(canhui_id):
    row = canhui_dao.find_by_id(canhui_id)
    if not row:
        not_found("台账记录不存在")
    if row["qian_dao_zhuang_tai"] == "已作废":
        from app.common.helpers import bad_request
        bad_request("这条记录已作废")
    canhui_dao.void(canhui_id)
    return {"msg": "台账记录已作废"}


def add_manual(huodong_id, xing_ming, dan_wei, phone):
    # 现场补录：有些单位没走线上报名，手工补进台账
    activity = huodong_dao.find_by_id(huodong_id)
    if not activity:
        not_found("活动不存在")
    if not xing_ming.strip() or not dan_wei.strip():
        from app.common.helpers import bad_request
        bad_request("姓名和单位不能为空")
    if not phone.strip():
        from app.common.helpers import bad_request
        bad_request("手机号不能为空")
    from app.common.helpers import is_phone
    if not is_phone(phone):
        from app.common.helpers import bad_request
        bad_request("手机号格式不对")
    if canhui_dao.find_by_phone(huodong_id, phone):
        from app.common.helpers import bad_request
        bad_request("台账里已有这个手机号")
    return canhui_dao.add(huodong_id, xing_ming.strip(),
                          dan_wei.strip(), phone)


def count_by_huodong(huodong_id):
    return canhui_dao.count_by_huodong(huodong_id)


def qian_dao_text(status):
    return {"未签到": "还没来", "已签到": "已到场",
            "已作废": "记录作废"}.get(status, status)


def batch_find(huodong_id, phones):
    return canhui_dao.batch_find_by_phones(huodong_id, phones)


def count_all():
    # 台账总人数，看板卡片用
    from app.dao import canhui_dao
    rows = canhui_dao.list_page(0, "", "", "", "", ye=1, da_xiao=1)
    return rows["total"]


def summary(huodong_id):
    # 单活动签到汇总卡片用
    activity = huodong_dao.find_by_id(huodong_id)
    if not activity:
        not_found("活动不存在")
    counts = canhui_dao.count_by_huodong(huodong_id)
    total = counts.get("已签到", 0) + counts.get("未签到", 0)
    return {
        "huodong_id": huodong_id,
        "ming_cheng": activity["ming_cheng"],
        "total": total,
        "signed": counts.get("已签到", 0),
        "unsigned": counts.get("未签到", 0),
        "voided": counts.get("已作废", 0),
        "sign_rate": round(counts.get("已签到", 0) * 100.0 / total)
        if total else 0,
    }


def batch_signin(huodong_id, phones, he_xiao_ren):
    # 名单批量签到：纸质名单一次录多个手机号
    results = {"ok": 0, "miss": [], "dup": []}
    for phone in phones:
        phone = (phone or "").strip()
        if not phone:
            continue
        row = canhui_dao.find_by_phone(huodong_id, phone)
        if not row:
            results["miss"].append(phone)
            continue
        if row["qian_dao_zhuang_tai"] == "已签到":
            results["dup"].append(phone)
            continue
        if row["qian_dao_zhuang_tai"] == "已作废":
            results["miss"].append(phone)
            continue
        canhui_dao.signin(row["id"], he_xiao_ren or "批量核验",
                       now_str())
        results["ok"] += 1
    return results
