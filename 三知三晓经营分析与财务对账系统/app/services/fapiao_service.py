from app.services import common_service


def dao_fa_piao_hao(conn, ri_qi):
    # 生成发票号：FP + 日期 + 三位序号
    suoyou = conn.execute(
        "SELECT COUNT(*) AS n FROM fapiao"
    ).fetchone()["n"]
    return "FP" + ri_qi.replace("-", "") + str(suoyou + 1).zfill(3)


def ji_suan_shui_e(kai_piao_jin_e, shui_lv):
    # 税额 = 开票金额 × 税率，保留两位
    if kai_piao_jin_e <= 0:
        return 0
    return round(float(kai_piao_jin_e) * float(shui_lv or 0), 2)


def fa_piao_yan_shou(conn, dingdan_id):
    # 查订单金额，判断开票金额是否超额
    hang = conn.execute(
        "SELECT jin_e FROM dingdan WHERE id = ?", (dingdan_id,)
    ).fetchone()
    if not hang:
        return None
    return hang["jin_e"]


def fa_piao_shu_ji_tong_ji(conn, kaishi, jieshu):
    # 开票汇总：已开票、未开票各多少张，税额合计
    if not kaishi or not jieshu:
        return None
    rows = conn.execute(
        "SELECT zhuang_tai, COUNT(*) AS zhang_shu, "
        "SUM(kai_piao_jin_e) AS jin_e_sum, "
        "SUM(shui_e) AS shui_e_sum "
        "FROM fapiao "
        "WHERE kai_piao_shijian >= ? AND kai_piao_shijian <= ? "
        "GROUP BY zhuang_tai",
        (kaishi, jieshu),
    ).fetchall()
    yi_kai = 0
    wei_kai = 0
    jin_e = 0
    shui_e = 0
    for r in rows:
        if r["zhuang_tai"] == "已开票":
            yi_kai = r["zhang_shu"]
            jin_e = float(r["jin_e_sum"] or 0)
            shui_e = float(r["shui_e_sum"] or 0)
        else:
            wei_kai = r["zhang_shu"]
    return {
        "yi_kai_zhang": yi_kai,
        "wei_kai_zhang": wei_kai,
        "jin_e_sum": common_service.huan_suan_lv(jin_e),
        "shui_e_sum": common_service.huan_suan_lv(shui_e),
    }


def dao_shui_zhong_ming_ci(shui_zhong):
    # 税种名称规范化，去掉首尾空格
    if not shui_zhong:
        return ""
    return shui_zhong.strip()


def shui_lv_yu_jie(shui_lv):
    # 税率范围校验：0 到 1 之间
    try:
        v = float(shui_lv)
    except (TypeError, ValueError):
        return False, "税率格式不对"
    if v < 0 or v > 1:
        return False, "税率应在 0 到 1 之间"
    return True, ""
