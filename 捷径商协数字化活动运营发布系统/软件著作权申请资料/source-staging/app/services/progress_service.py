from app.dao import baoming_dao, huodong_dao, canhui_dao


def baoming_progress(huodong_id):
    # 报名进度：报名数/上限，列表页进度条用
    activity = huodong_dao.find_by_id(huodong_id)
    if not activity:
        from app.common.helpers import not_found
        not_found("活动不存在")
    bao = baoming_dao.count_by_huodong(huodong_id)
    current = bao.get("待审核", 0) + bao.get("通过", 0)
    limit = activity["bao_ming_shang_xian"]
    return {
        "huodong_id": huodong_id,
        "current": current,
        "limit": limit,
        "percent": round(current * 100.0 / limit) if limit else 0,
        "full": current >= limit,
        "status": bao,
    }


def activity_baoming_list(huodong_id, zhuang_tai="", ye=1, da_xiao=20):
    # 活动详情里的报名列表 tab
    return baoming_dao.list_page(huodong_id, "", "", "", zhuang_tai,
                                 "", "", ye, da_xiao)


def canhui_brief(huodong_id):
    # 活动详情里的台账摘要卡片
    counts = canhui_dao.count_by_huodong(huodong_id)
    signed = counts.get("已签到", 0)
    total = signed + counts.get("未签到", 0)
    return {
        "total": total,
        "signed": signed,
        "unsigned": counts.get("未签到", 0),
        "voided": counts.get("已作废", 0),
        "sign_rate": round(signed * 100.0 / total) if total else 0,
    }


def fujian_brief(huodong_id):
    from app.dao import fujian_dao
    total = fujian_dao.list_page(huodong_id, ye=1, da_xiao=1)["total"]
    return {"total": total}


def tongzhi_brief(huodong_id):
    from app.dao import tongzhi_dao
    return {"total": tongzhi_dao.count_by_huodong(huodong_id)}
