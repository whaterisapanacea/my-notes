from app.dao import baoming_dao, canhui_dao


def auditor_stats(start="", end=""):
    # 审核员工作量：谁审了多少条、通过率多少，考核参考
    rows = baoming_dao.export_rows(0, "", start, end)
    stats = {}
    for r in rows:
        name = r["shen_he_ren"] or "未分配"
        item = stats.setdefault(name, {"name": name,
                                       "total": 0, "pass": 0,
                                       "reject": 0})
        item["total"] += 1
        if r["zhuang_tai"] == "通过":
            item["pass"] += 1
        elif r["zhuang_tai"] == "驳回":
            item["reject"] += 1
    result = list(stats.values())
    for item in result:
        item["pass_rate"] = round(item["pass"] * 100.0
                                  / item["total"]) if item["total"] else 0
    result.sort(key=lambda x: x["total"], reverse=True)
    return result


def signer_stats(start="", end=""):
    # 核验人工作量：谁核的签到多
    rows = canhui_dao.export_rows()
    stats = {}
    for r in rows:
        name = r["he_xiao_ren"] or "未记录"
        item = stats.setdefault(name, {"name": name, "total": 0})
        if r["qian_dao_zhuang_tai"] == "已签到":
            item["total"] += 1
    result = list(stats.values())
    result.sort(key=lambda x: x["total"], reverse=True)
    return result[:10]
