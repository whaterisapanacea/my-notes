from app.common.helpers import bad_request, now_str
from app.dao import baoming_dao, canhui_dao


def batch_audit(baoming_ids, result, yi_jian, shen_he_ren):
    # 勾选多条一次审完，例会同场次报名集中处理
    if result not in ("通过", "驳回"):
        bad_request("审核结果只能是通过或驳回")
    if result == "驳回" and not yi_jian.strip():
        bad_request("批量驳回也要写个统一理由")
    done = 0
    skipped = []
    for bid in baoming_ids:
        row = baoming_dao.find_by_id(bid)
        if not row:
            skipped.append(bid)
            continue
        if row["zhuang_tai"] != "待审核":
            skipped.append(bid)
            continue
        baoming_dao.audit(bid, result, yi_jian.strip(),
                         shen_he_ren, now_str())
        if result == "通过":
            _add_canhui(dict(row))
        done += 1
    return {"done": done, "skipped": skipped}


def _add_canhui(row):
    exists = canhui_dao.find_by_phone(row["huodong_id"],
                                     row["shou_ji_phone"])
    if exists:
        return
    canhui_dao.add(row["huodong_id"], row["xing_ming"],
                   row["dan_wei"], row["shou_ji_phone"], now_str())


def batch_void(baoming_ids):
    done = 0
    for bid in baoming_ids:
        row = baoming_dao.find_by_id(bid)
        if not row or row["zhuang_tai"] == "作废":
            continue
        baoming_dao.void(bid)
        canhui = canhui_dao.find_by_phone(row["huodong_id"],
                                         row["shou_ji_phone"])
        if canhui and canhui["qian_dao_zhuang_tai"] != "已签到":
            canhui_dao.void(canhui["id"])
        done += 1
    return done


def today_stats():
    # 今日动态：新增报名、签到、通知，看板"今日"卡片用
    from app.common.helpers import today_str
    from app.dao import canhui_dao, huodong_dao, tongzhi_dao
    today = today_str()
    rows = baoming_dao.export_rows(0, "", today, today)
    new_baoming = len(rows)
    signed = 0
    activities = huodong_dao.list_page("", 0, "", "", "", ye=1, da_xiao=500)["rows"]
    for a in activities:
        counts = canhui_dao.count_by_huodong(a["id"])
        signed += counts.get("已签到", 0)
    today_tongzhi = [t for t in tongzhi_dao.list_page("", ye=1, da_xiao=200)["rows"]
                     if (t["create_time"] or "")[:10] == today]
    return {
        "new_baoming": new_baoming,
        "signed": signed,
        "tongzhi": len(today_tongzhi),
    }
