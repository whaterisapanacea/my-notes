import json

from app.common.helpers import (bad_request, conflict, is_email, is_phone,
                                 need_fields, not_found, now_str)
from app.common.window import can_baoming
from app.dao import baoming_dao, huodong_dao, canhui_dao, moban_dao
from app.services import huodong_service, moban_service

VALID_STATUS = ("待审核", "通过", "驳回", "作废")


def submit(data, huodong_id):
    activity = huodong_dao.find_public(huodong_id)
    if not activity:
        not_found("活动不存在或还没发布")
    activity = dict(activity)
    if not can_baoming(activity):
        bad_request("活动已经开始了，报名通道已关闭")
    need_fields(data, "xing_ming", "dan_wei", "shou_ji_phone")
    if not is_phone(data.shou_ji_phone):
        bad_request("手机号格式不对，要11位")
    if data.you_xiang and not is_email(data.you_xiang):
        bad_request("邮箱格式不对")
    # 报名人数按待审核+已通过算，已满就不再收
    counts = baoming_dao.count_by_huodong(huodong_id)
    current = counts.get("待审核", 0) + counts.get("通过", 0)
    if current >= activity["bao_ming_shang_xian"]:
        bad_request("报名人数已满（%d/%d）" %
                    (current, activity["bao_ming_shang_xian"]))
    # 同一活动同手机号只收一次有效报名，重复提交直接拦下
    dup = baoming_dao.find_by_phone(huodong_id, data.shou_ji_phone)
    if dup:
        conflict("这个手机号已经报过名了，别重复提交")
    zi_ding_yi = {}
    moban = _pick_moban(activity)
    if moban:
        zi_ding_yi = moban_service.check_values(moban, data.zi_ding_yi)
    baoming_dao.submit(huodong_id, data.xing_ming.strip(),
                       data.dan_wei.strip(), data.shou_ji_phone,
                       data.you_xiang.strip(),
                       json.dumps(zi_ding_yi, ensure_ascii=False),
                       now_str())
    return {"msg": "报名提交成功，等审核结果"}


def _pick_moban(activity):
    moban_id = activity.get("moban_id")
    if moban_id:
        return moban_dao.find_by_id(moban_id)
    # 没选模板的活动取第一个模板的详情，带字段定义
    mobans = moban_dao.list_page("", ye=1, da_xiao=100)["rows"]
    if not mobans:
        return None
    return moban_dao.find_by_id(mobans[0]["id"])


def search(huodong_id=0, xing_ming="", dan_wei="", shou_ji="",
           zhuang_tai="", start="", end="", ye=1, da_xiao=10):
    if zhuang_tai and zhuang_tai not in VALID_STATUS:
        bad_request("审核状态取值不对")
    return baoming_dao.list_page(huodong_id, xing_ming, dan_wei,
                                shou_ji, zhuang_tai, start, end,
                                ye, da_xiao)


def list_by_huodong(huodong_id, zhuang_tai="", ye=1, da_xiao=10):
    return search(huodong_id=huodong_id, zhuang_tai=zhuang_tai,
                  ye=ye, da_xiao=da_xiao)


def audit(baoming_id, data, shen_he_ren):
    row = baoming_dao.find_by_id(baoming_id)
    if not row:
        not_found("报名记录不存在")
    row = dict(row)
    if row["zhuang_tai"] == "作废":
        bad_request("这条报名已作废，不能再审")
    if row["zhuang_tai"] != "待审核":
        bad_request("这条报名已经审过了，刷新看看")
    if data.shen_he_result not in ("通过", "驳回"):
        bad_request("审核结果只能是通过或驳回")
    if data.shen_he_result == "驳回" and not data.shen_he_yi_jian.strip():
        bad_request("驳回要写理由，好让人家改")
    baoming_dao.audit(baoming_id, data.shen_he_result,
                      data.shen_he_yi_jian.strip(), shen_he_ren,
                      now_str())
    if data.shen_he_result == "通过":
        _add_canhui(row)
    return {"msg": "审核已处理"}


def _add_canhui(row):
    # 审核通过就自动进参会台账，省得再抄一遍
    exists = canhui_dao.find_by_phone(row["huodong_id"],
                                     row["shou_ji_phone"])
    if exists:
        return
    canhui_dao.add(row["huodong_id"], row["xing_ming"], row["dan_wei"],
                   row["shou_ji_phone"], now_str())


def void(baoming_id):
    row = baoming_dao.find_by_id(baoming_id)
    if not row:
        not_found("报名记录不存在")
    if row["zhuang_tai"] == "作废":
        bad_request("这条报名已经作废了")
    baoming_dao.void(baoming_id)
    # 台账里对应的记录也一并作废，人没来但台账还挂着会算错数
    canhui = canhui_dao.find_by_phone(row["huodong_id"],
                                      row["shou_ji_phone"])
    if canhui and canhui["qian_dao_zhuang_tai"] != "已签到":
        canhui_dao.void(canhui["id"])


def reaudit(baoming_id, data, shen_he_ren):
    # 管理员复核已通过的报名：情况有变可以驳回并同步作废台账
    row = baoming_dao.find_by_id(baoming_id)
    if not row:
        not_found("报名记录不存在")
    if row["zhuang_tai"] != "通过":
        bad_request("只有已通过的报名才能复核")
    if data.shen_he_result != "驳回":
        bad_request("复核只能改为驳回")
    if not data.shen_he_yi_jian.strip():
        bad_request("复核驳回要写清楚原因")
    baoming_dao.audit(baoming_id, "驳回",
                     data.shen_he_yi_jian.strip(), shen_he_ren,
                     now_str())
    canhui = canhui_dao.find_by_phone(row["huodong_id"],
                                      row["shou_ji_phone"])
    if canhui and canhui["qian_dao_zhuang_tai"] != "已签到":
        canhui_dao.void(canhui["id"])
    return {"msg": "已通过报名已复核驳回"}


def phone_exists(huodong_id, phone):
    return baoming_dao.find_by_phone(huodong_id, phone) is not None


def status_text(status):
    return {"待审核": "等待审核", "通过": "审核通过",
            "驳回": "已驳回", "作废": "已作废"}.get(status, status)


def count_today():
    return baoming_dao.count_today()


def count_by_huodong_status(huodong_id):
    # 活动详情页状态计数卡片
    return baoming_dao.count_by_huodong(huodong_id)


def export_by_phone(phone):
    # 按手机号导出个人报名历史
    return baoming_dao.export_by_phone(phone)


def activity_tab_data(huodong_id):
    # 活动详情页三个 tab 的数据一次取全
    bao = baoming_dao.list_page(huodong_id, "", "", "", "", "", "",
                                ye=1, da_xiao=200)["rows"]
    from app.services.progress_service import canhui_brief
    return {
        "baoming_rows": bao,
        "canhui": canhui_brief(huodong_id),
    }


def rejected_hint(huodong_id, phone):
    # 报名页展示上次的驳回理由，让人改得有的放矢
    row = baoming_dao.find_rejected(huodong_id, phone)
    if not row:
        return ""
    return row["shen_he_yi_jian"] or ""


def void_by_huodong(huodong_id):
    # 活动取消时把报名一并作废，流程服务调用
    rows = baoming_dao.list_page(huodong_id, "", "", "", "待审核",
                                 "", "", ye=1, da_xiao=500)["rows"]
    for r in rows:
        baoming_dao.void(r["id"])
    rows = baoming_dao.list_page(huodong_id, "", "", "", "通过",
                                 "", "", ye=1, da_xiao=500)["rows"]
    for r in rows:
        baoming_dao.void(r["id"])
        canhui = canhui_dao.find_by_phone(huodong_id,
                                          r["shou_ji_phone"])
        if canhui and canhui["qian_dao_zhuang_tai"] != "已签到":
            canhui_dao.void(canhui["id"])


def export_rows(huodong_id=0, zhuang_tai="", start="", end=""):
    return baoming_dao.export_rows(huodong_id, zhuang_tai, start, end)


def fill_canhui_from_baoming(huodong_id):
    # 兜底：历史数据里审核通过了但台账没生成的，补齐
    fixed = 0
    rows = baoming_dao.list_page(huodong_id, "", "", "", "通过", "", "",
                                ye=1, da_xiao=500)
    for r in rows["rows"]:
        exists = canhui_dao.find_by_phone(huodong_id,
                                         r["shou_ji_phone"])
        if exists:
            continue
        canhui_dao.add(huodong_id, r["xing_ming"], r["dan_wei"],
                       r["shou_ji_phone"],
                       r["shen_he_shijian"] or now_str())
        fixed += 1
    return fixed
