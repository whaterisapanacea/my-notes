from app.dao import (baoming_dao, canhui_dao, fenlei_dao, huodong_dao)


def activity_signin_rank(limit=10):
    # 签到活跃榜：哪些活动签到率最高，台账报表页展示
    rows = huodong_dao.list_page("", 0, "", "", "", ye=1, da_xiao=500)["rows"]
    ranked = []
    for a in rows:
        bao = baoming_dao.count_by_huodong(a["id"])
        total_bao = sum(bao.values())
        if total_bao < 1:
            continue
        qd = canhui_dao.count_by_huodong(a["id"])
        signed = qd.get("已签到", 0)
        canhui = signed + qd.get("未签到", 0)
        if canhui < 1:
            continue
        ranked.append({
            "id": a["id"], "ming_cheng": a["ming_cheng"],
            "baoming_count": total_bao,
            "canhui_count": canhui,
            "signed": signed,
            "sign_rate": round(signed * 100.0 / canhui),
        })
    ranked.sort(key=lambda x: x["sign_rate"], reverse=True)
    return ranked[:limit]


def fenlei_importance():
    # 分类重要性：活动数+报名数加权，分类管理页排序参考
    rows = fenlei_dao.list_page("", ye=1, da_xiao=100)["rows"]
    result = []
    for f in rows:
        result.append({
            "id": f["id"], "ming_cheng": f["ming_cheng"],
            "huodong_count": f["huodong_count"],
            "score": f["huodong_count"] * 3,
        })
    result.sort(key=lambda x: x["score"], reverse=True)
    return result


def huodong_load():
    # 运营负荷：各状态活动数，看板排期用
    status = huodong_dao.count_by_status()
    total = sum(status.values())
    return {
        "status": status,
        "total": total,
        "draft": status.get("草稿", 0),
        "open": status.get("已发布", 0) + status.get("进行中", 0),
        "closed": status.get("已结束", 0),
        "cancelled": status.get("已取消", 0),
    }
