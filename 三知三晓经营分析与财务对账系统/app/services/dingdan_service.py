from app.services import common_service


def dingdan_tong_ji_by_xiaoqu(conn, kaishi, jieshu):
    # 按校区汇总订单：每个校区多少单、多少钱
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND xiaDan_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND xiaDan_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT xiaoqu_id, COUNT(*) AS dan_shu, "
        "SUM(jin_e) AS jin_e_sum "
        "FROM (SELECT * FROM dingdan" + tiaojian + ") "
        "GROUP BY xiaoqu_id ORDER BY jin_e_sum DESC",
        canshu,
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "xiaoqu_id": r["xiaoqu_id"],
            "xiaoqu_ming": common_service.dao_xiaoqu_ming_ci(
                conn, r["xiaoqu_id"]),
            "dan_shu": r["dan_shu"],
            "jin_e_sum": common_service.huan_suan_lv(r["jin_e_sum"]),
        })
    return out


def dingdan_tong_ji_by_kecheng(conn, kaishi, jieshu):
    # 按课程汇总订单：每个课程多少单、多少钱
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND xiaDan_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND xiaDan_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT kecheng_id, COUNT(*) AS dan_shu, "
        "SUM(jin_e) AS jin_e_sum "
        "FROM (SELECT * FROM dingdan" + tiaojian + ") "
        "GROUP BY kecheng_id ORDER BY jin_e_sum DESC",
        canshu,
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "kecheng_id": r["kecheng_id"],
            "kecheng_ming": common_service.dao_kecheng_ming_ci(
                conn, r["kecheng_id"]),
            "dan_shu": r["dan_shu"],
            "jin_e_sum": common_service.huan_suan_lv(r["jin_e_sum"]),
        })
    return out


def dingdan_tong_ji_by_qudao(conn, kaishi, jieshu):
    # 按渠道汇总订单：每个渠道多少单、多少钱
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND xiaDan_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND xiaDan_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT qudao_id, COUNT(*) AS dan_shu, "
        "SUM(jin_e) AS jin_e_sum "
        "FROM (SELECT * FROM dingdan" + tiaojian + ") "
        "GROUP BY qudao_id ORDER BY jin_e_sum DESC",
        canshu,
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "qudao_id": r["qudao_id"],
            "qudao_ming": common_service.dao_qudao_ming_ci(
                conn, r["qudao_id"]),
            "dan_shu": r["dan_shu"],
            "jin_e_sum": common_service.huan_suan_lv(r["jin_e_sum"]),
        })
    return out


def dingdan_yue_tong_ji(conn, kaishi, jieshu):
    # 按月汇总订单金额，订单月度走势用
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND xiaDan_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND xiaDan_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT strftime('%Y-%m', xiaDan_shijian) AS yue_fen, "
        "COUNT(*) AS dan_shu, SUM(jin_e) AS jin_e_sum "
        "FROM (SELECT * FROM dingdan" + tiaojian + ") "
        "GROUP BY yue_fen ORDER BY yue_fen",
        canshu,
    ).fetchall()
    return [[r["yue_fen"], r["dan_shu"],
             common_service.huan_suan_lv(r["jin_e_sum"])] for r in rows]


def dingdan_zhuang_tai_tong_ji(conn, kaishi, jieshu):
    # 按状态汇总订单：已支付、未支付各多少笔
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND xiaDan_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND xiaDan_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT zhuang_tai, COUNT(*) AS shu, SUM(jin_e) AS jin_e_sum "
        "FROM (SELECT * FROM dingdan" + tiaojian + ") "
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
