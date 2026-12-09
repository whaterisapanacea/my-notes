from app.dao import (huodong_dao, baoming_dao, canhui_dao,
                     fenlei_dao, fujian_dao, tongzhi_dao)
from app.services.huodong_service import parse_time


def overview(start="", end=""):
    # 时间范围按活动开始时间筛，筛完再统计
    page = huodong_dao.list_page("", 0, "", start, end, ye=1, da_xiao=500)
    activities = page["rows"]
    status_count = huodong_dao.count_by_status()
    baoming_status = baoming_dao.count_by_status()

    total_baoming = sum(baoming_status.values())
    signed = 0
    unsigned = 0
    canhui_total = 0
    for a in activities:
        counts = canhui_dao.count_by_huodong(a["id"])
        signed += counts.get("已签到", 0)
        unsigned += counts.get("未签到", 0)
        canhui_total += signed + unsigned
    rate = round(signed * 100.0 / canhui_total) if canhui_total else 0
    return {
        "huodong_count": len(activities),
        "status_count": status_count,
        "baoming_total": total_baoming,
        "baoming_status": baoming_status,
        "canhui_signed": signed,
        "canhui_unsigned": unsigned,
        "canhui_total": canhui_total,
        "pending": baoming_status.get("待审核", 0),
        "rejected": baoming_status.get("驳回", 0),
        "voided": baoming_status.get("作废", 0),
        "sign_rate": rate,
        "fujian_count": fujian_dao.list_page(ye=1, da_xiao=1)["total"],
        "tongzhi_count": tongzhi_dao.list_page("", ye=1, da_xiao=1)["total"],
    }


def by_status():
    # 报名按审核状态分布，看板环形图用
    return baoming_dao.count_by_status()


def by_type(start="", end=""):
    page = huodong_dao.list_page("", 0, "", start, end, ye=1, da_xiao=500)
    result = []
    for f in fenlei_dao.public_names():
        ids = [a["id"] for a in page["rows"]
               if a["fenlei_id"] == f["id"]]
        item = {"fenlei_id": f["id"], "fenlei_name": f["ming_cheng"],
                "huodong_count": len(ids), "baoming_count": 0,
                "tong_guo_count": 0}
        bao = {}
        for i in ids:
            for k, v in baoming_dao.count_by_huodong(i).items():
                bao[k] = bao.get(k, 0) + v
        item["baoming_count"] = sum(bao.values())
        item["tong_guo_count"] = bao.get("通过", 0)
        result.append(item)
    other_ids = [a["id"] for a in page["rows"] if not a["fenlei_id"]]
    if other_ids:
        bao = {}
        for i in other_ids:
            for k, v in baoming_dao.count_by_huodong(i).items():
                bao[k] = bao.get(k, 0) + v
        result.append({"fenlei_id": 0, "fenlei_name": "未分类",
                       "huodong_count": len(other_ids),
                       "baoming_count": sum(bao.values()),
                       "tong_guo_count": bao.get("通过", 0)})
    return result


def by_month(start="", end=""):
    page = huodong_dao.list_page("", 0, "", start, end, ye=1, da_xiao=500)
    months = {}
    for a in page["rows"]:
        key = a["kaishi_shijian"][:7]
        item = months.setdefault(key, {"month": key,
                                       "huodong_count": 0,
                                       "baoming_count": 0,
                                       "tong_guo_count": 0})
        item["huodong_count"] += 1
        bao = baoming_dao.count_by_huodong(a["id"])
        item["baoming_count"] += sum(bao.values())
        item["tong_guo_count"] += bao.get("通过", 0)
    return sorted(months.values(), key=lambda x: x["month"])


def recent(ye=1, da_xiao=8):
    # 最近活动一览，看板用
    page = huodong_dao.list_page("", 0, "", "", "", ye=1, da_xiao=500)
    items = []
    for a in page["rows"][: da_xiao * ye]:
        bao = baoming_dao.count_by_huodong(a["id"])
        items.append({
            "id": a["id"], "ming_cheng": a["ming_cheng"],
            "fenlei_ming_cheng": a["fenlei_ming_cheng"] or "未分类",
            "kaishi_shijian": a["kaishi_shijian"],
            "zhuang_tai": a["zhuang_tai"],
            "baoming_count": sum(bao.values()),
            "tong_guo_count": bao.get("通过", 0),
            "pending_count": bao.get("待审核", 0),
        })
    return items


def activity_detail(huodong_id):
    activity = huodong_dao.find_by_id(huodong_id)
    if not activity:
        from app.common.helpers import not_found
        not_found("活动不存在")
    activity = dict(activity)
    bao = baoming_dao.count_by_huodong(huodong_id)
    qd = canhui_dao.count_by_huodong(huodong_id)
    activity["baoming_count"] = sum(bao.values())
    activity["baoming_status"] = bao
    activity["qian_dao_count"] = qd.get("已签到", 0)
    activity["weiji_count"] = qd.get("未签到", 0)
    activity["fujian_count"] = fujian_dao.list_page(huodong_id, ye=1, da_xiao=1)["total"]
    activity["tongzhi_count"] = tongzhi_dao.count_by_huodong(huodong_id)
    return activity


def fenlei_option():
    # 分类下拉：活动编辑页用，带活动数排序
    rows = []
    for f in fenlei_dao.list_page("", ye=1, da_xiao=100)["rows"]:
        rows.append({"id": f["id"], "ming_cheng": f["ming_cheng"],
                     "huodong_count": f["huodong_count"]})
    return rows


def pending_count():
    from app.dao import baoming_dao
    return baoming_dao.count_by_status().get("待审核", 0)


def fujian_count():
    from app.dao import fujian_dao
    return fujian_dao.list_page(ye=1, da_xiao=1)["total"]


def fujian_recent(ye=1, da_xiao=10):
    from app.dao import fujian_dao
    return fujian_dao.recent(ye, da_xiao)


def total_cards():
    # 看板顶部四个总数字段：场次、累计报名、累计签到、签到率
    status = huodong_dao.count_by_status()
    bao = baoming_dao.count_by_status()
    signed = canhui_dao.count_signed_total()
    total_bao = sum(bao.values())
    return {
        "huodong_count": sum(status.values()),
        "baoming_total": total_bao,
        "canhui_signed": signed,
        "sign_rate": round(signed * 100.0 / total_bao) if total_bao else 0,
    }


def fujian_stats():
    # 附件总量与类型分布，看板附件卡片用
    from app.dao import fujian_dao
    return {
        "count": fujian_dao.list_page(ye=1, da_xiao=1)["total"],
        "by_type": fujian_dao.count_by_type(),
    }


def monthly_compare():
    # 报名环比：本月 vs 上月
    from app.common.field_types import month_keys
    rows = baoming_dao.export_rows(0, "", "", "")
    keys = month_keys(2)
    buckets = dict.fromkeys(keys, 0)
    for r in rows:
        key = (r["ti_jiao_shijian"] or "")[:7]
        if key in buckets:
            buckets[key] += 1
    this_key = keys[-1]
    last_key = keys[-2]
    this_count = buckets[this_key]
    last_count = buckets[last_key]
    diff = this_count - last_count
    return {
        "this_month": this_key,
        "this_count": this_count,
        "last_month": last_key,
        "last_count": last_count,
        "diff": diff,
        "diff_text": ("+%d" % diff) if diff > 0
        else ("%d" % diff),
    }


def trend(months=6):
    # 近几个月报名趋势，按提交月份归组
    from app.common.field_types import month_keys
    rows = baoming_dao.export_rows(0, "", "", "")
    buckets = dict.fromkeys(month_keys(months), 0)
    for r in rows:
        key = (r["ti_jiao_shijian"] or "")[:7]
        if key in buckets:
            buckets[key] += 1
    return [{"month": k, "count": v}
            for k, v in sorted(buckets.items())]
