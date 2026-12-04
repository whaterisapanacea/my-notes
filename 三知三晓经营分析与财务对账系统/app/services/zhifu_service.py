from app.services import common_service


def zhifu_tong_ji_by_fangshi(conn, kaishi, jieshu):
    # 按支付方式汇总：每种方式多少笔、多少钱
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND zhifu_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhifu_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT zhifu_fangshi, COUNT(*) AS bi_shu, "
        "SUM(jin_e) AS jin_e_sum "
        "FROM (SELECT * FROM zhifu_liushui" + tiaojian + ") "
        "GROUP BY zhifu_fangshi ORDER BY jin_e_sum DESC",
        canshu,
    ).fetchall()
    out = []
    zong_jin_e = 0
    zong_bi_shu = 0
    for r in rows:
        jin_e = common_service.huan_suan_lv(r["jin_e_sum"])
        out.append({
            "zhifu_fangshi": r["zhifu_fangshi"],
            "bi_shu": r["bi_shu"],
            "jin_e_sum": jin_e,
        })
        zong_jin_e += float(r["jin_e_sum"] or 0)
        zong_bi_shu += r["bi_shu"]
    return {
        "lie_biao": out,
        "zong_jin_e": common_service.huan_suan_lv(zong_jin_e),
        "zong_bi_shu": zong_bi_shu,
    }


def zhifu_tong_ji_by_ri(conn, kaishi, jieshu):
    # 按日汇总支付金额，支付走势用
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND zhifu_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhifu_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT date(zhifu_shijian) AS ri_qi, "
        "COUNT(*) AS bi_shu, SUM(jin_e) AS jin_e_sum "
        "FROM (SELECT * FROM zhifu_liushui" + tiaojian + ") "
        "GROUP BY ri_qi ORDER BY ri_qi",
        canshu,
    ).fetchall()
    return [[r["ri_qi"], r["bi_shu"],
             common_service.huan_suan_lv(r["jin_e_sum"])] for r in rows]


def zhifu_lou_dan_jin_e(conn, kaishi, jieshu):
    # 区间内的支付流水总额（对账时判断漏单金额用）
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND zhifu_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhifu_shijian <= ?"
        canshu.append(jieshu)
    row = conn.execute(
        "SELECT COALESCE(SUM(jin_e),0) AS s, COUNT(*) AS n "
        "FROM (SELECT * FROM zhifu_liushui" + tiaojian + ")",
        canshu,
    ).fetchone()
    return common_service.huan_suan_lv(row["s"]), row["n"]


def zhifu_zhuang_tai_tong_ji(conn, kaishi, jieshu):
    # 按状态汇总支付流水：成功、失败各多少笔
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND zhifu_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhifu_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT zhuang_tai, COUNT(*) AS shu, "
        "SUM(jin_e) AS jin_e_sum "
        "FROM (SELECT * FROM zhifu_liushui" + tiaojian + ") "
        "GROUP BY zhuang_tai",
        canshu,
    ).fetchall()
    out = {}
    for r in rows:
        out[r["zhuang_tai"]] = {
            "shu": r["shu"],
            "jin_e_sum": common_service.huan_suan_lv(r["jin_e_sum"]),
        }
    return out
