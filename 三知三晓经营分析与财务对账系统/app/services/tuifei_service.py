from app.services import common_service


def ji_suan_tui_fei_tong_ji(conn, kaishi, jieshu):
    # 退费汇总：按校区、按月归堆退费金额
    if not kaishi or not jieshu:
        return None
    rows = conn.execute(
        "SELECT xiaoqu_id, SUM(zhi_zhi) AS jin_e_sum, "
        "SUM(shu_liang) AS ren_shu "
        "FROM (SELECT * FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'tui_fei' "
        "AND zhou_qi >= ? AND zhou_qi <= ?) "
        "GROUP BY xiaoqu_id ORDER BY jin_e_sum DESC",
        (kaishi, jieshu),
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "xiaoqu_id": r["xiaoqu_id"],
            "xiaoqu_ming": common_service.dao_xiaoqu_ming_ci(
                conn, r["xiaoqu_id"]),
            "jin_e_sum": common_service.huan_suan_lv(r["jin_e_sum"]),
            "ren_shu": r["ren_shu"],
        })
    return out


def tui_fei_shen_qing_yan_shou(conn, shen_qing_id):
    # 查一条退费申请的订单金额，判断退费是否超额
    hang = conn.execute(
        "SELECT t.tui_fei_jin_e, d.jin_e "
        "FROM tuifei_shenqing t LEFT JOIN dingdan d "
        "ON t.dingdan_id = d.id WHERE t.id = ?",
        (shen_qing_id,),
    ).fetchone()
    if not hang:
        return None, None
    return hang["tui_fei_jin_e"], hang["jin_e"]


def tui_fei_jin_e_yu_zhi(tui_fei_jin_e, dingdan_jin_e):
    # 退费金额不能超过订单金额，也不能小于 0
    if tui_fei_jin_e <= 0:
        return False, "退费金额必须大于 0"
    if dingdan_jin_e and tui_fei_jin_e > dingdan_jin_e:
        return False, "退费金额不能超过订单金额 " + str(dingdan_jin_e)
    return True, ""


def dao_shen_qing_hao(conn, ri_qi):
    # 生成退费申请号：TF + 日期 + 三位序号
    suoyou = conn.execute(
        "SELECT COUNT(*) AS n FROM tuifei_shenqing"
    ).fetchone()["n"]
    return "TF" + ri_qi.replace("-", "") + str(suoyou + 1).zfill(3)


def tui_fei_jindu_wan_cheng_lv(conn, shen_qing_id):
    # 退款进度完成率：已完成节点 / 总节点
    rows = conn.execute(
        "SELECT zhuang_tai FROM tuifei_jindu WHERE shen_qing_id = ?",
        (shen_qing_id,),
    ).fetchall()
    if not rows:
        return 0
    wan_cheng = sum(1 for r in rows if r["zhuang_tai"] == "已完成")
    return round(wan_cheng / len(rows) * 100, 1)


def tui_fei_hui_zong(conn, kaishi, jieshu):
    # 退费申请区间汇总：待审批、已批准、已驳回各多少条
    if not kaishi or not jieshu:
        return None
    rows = conn.execute(
        "SELECT zhuang_tai, COUNT(*) AS shu "
        "FROM tuifei_shenqing "
        "WHERE shen_qing_shijian >= ? AND shen_qing_shijian <= ? "
        "GROUP BY zhuang_tai",
        (kaishi, jieshu),
    ).fetchall()
    dai = 0
    pi_zhun = 0
    bo_hui = 0
    for r in rows:
        if r["zhuang_tai"] == "待审批":
            dai = r["shu"]
        elif r["zhuang_tai"] == "已批准":
            pi_zhun = r["shu"]
        elif r["zhuang_tai"] == "已驳回":
            bo_hui = r["shu"]
    jin_e = conn.execute(
        "SELECT COALESCE(SUM(tui_fei_jin_e),0) AS s FROM tuifei_shenqing "
        "WHERE shen_qing_shijian >= ? AND shen_qing_shijian <= ?",
        (kaishi, jieshu),
    ).fetchone()["s"]
    return {
        "dai_shen_pi": dai,
        "yi_pi_zhun": pi_zhun,
        "yi_bo_hui": bo_hui,
        "jin_e_sum": common_service.huan_suan_lv(jin_e),
    }
