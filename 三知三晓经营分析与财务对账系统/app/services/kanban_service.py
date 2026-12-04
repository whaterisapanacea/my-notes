from app.services import common_service


def su_yue_kanban(conn, zhi_biao_lei_xing, kaishi, jieshu, xiaoqu_id,
                  kecheng_id, qudao_id):
    # 月度汇总：把看板数据按月归堆，六类指标各自的月度走势
    if zhi_biao_lei_xing not in ("ying_shou", "ke_xiao", "dao_fang",
                                 "zhuan_hua", "xu_fei", "tui_fei"):
        return None
    tiaojian = " WHERE 1=1"
    canshu = []
    if zhi_biao_lei_xing:
        tiaojian += " AND zhi_biao_lei_xing = ?"
        canshu.append(zhi_biao_lei_xing)
    if kaishi:
        tiaojian += " AND zhou_qi >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhou_qi <= ?"
        canshu.append(jieshu)
    if xiaoqu_id:
        tiaojian += " AND xiaoqu_id = ?"
        canshu.append(xiaoqu_id)
    if kecheng_id:
        tiaojian += " AND kecheng_id = ?"
        canshu.append(kecheng_id)
    if qudao_id:
        tiaojian += " AND qudao_id = ?"
        canshu.append(qudao_id)
    rows = conn.execute(
        "SELECT strftime('%Y-%m', zhou_qi) AS yue_fen, "
        "SUM(zhi_zhi) AS zhi_zhi_sum, SUM(shu_liang) AS shu_liang_sum, "
        "COUNT(*) AS tiao_shu "
        "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
        "GROUP BY yue_fen ORDER BY yue_fen",
        canshu,
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "yue_fen": r["yue_fen"],
            "zhi_zhi_sum": common_service.huan_suan_lv(r["zhi_zhi_sum"]),
            "shu_liang_sum": r["shu_liang_sum"],
            "tiao_shu": r["tiao_shu"],
            "zhi_biao_ming": common_service.dao_zhi_biao_ming(
                zhi_biao_lei_xing),
        })
    return out


def su_zhou_kanban(conn, zhi_biao_lei_xing, kaishi, jieshu, xiaoqu_id):
    # 按周汇总：看板数据按周归堆，周报趋势用
    if zhi_biao_lei_xing not in ("ying_shou", "ke_xiao", "dao_fang",
                                 "zhuan_hua", "xu_fei", "tui_fei"):
        return None
    tiaojian = " WHERE 1=1"
    canshu = []
    if zhi_biao_lei_xing:
        tiaojian += " AND zhi_biao_lei_xing = ?"
        canshu.append(zhi_biao_lei_xing)
    if kaishi:
        tiaojian += " AND zhou_qi >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhou_qi <= ?"
        canshu.append(jieshu)
    if xiaoqu_id:
        tiaojian += " AND xiaoqu_id = ?"
        canshu.append(xiaoqu_id)
    # SQLite 没有 strftime 之外的周函数，用日期减 weekday 推算周一分组
    rows = conn.execute(
        "SELECT (date(zhou_qi) - "
        "(CAST(strftime('%w', zhou_qi) AS INTEGER))) AS zhou_yi, "
        "SUM(zhi_zhi) AS zhi_zhi_sum, SUM(shu_liang) AS shu_liang_sum, "
        "COUNT(*) AS tiao_shu "
        "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
        "GROUP BY zhou_yi ORDER BY zhou_yi",
        canshu,
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "zhou_yi": r["zhou_yi"],
            "zhi_zhi_sum": common_service.huan_suan_lv(r["zhi_zhi_sum"]),
            "shu_liang_sum": r["shu_liang_sum"],
            "tiao_shu": r["tiao_shu"],
            "zhi_biao_ming": common_service.dao_zhi_biao_ming(
                zhi_biao_lei_xing),
        })
    return out


def su_xiaoqu_pai_ming(conn, zhi_biao_lei_xing, kaishi, jieshu):
    # 校区排名：各校区该指标的合计，从高到低
    if zhi_biao_lei_xing not in ("ying_shou", "ke_xiao", "dao_fang",
                                 "zhuan_hua", "xu_fei", "tui_fei"):
        return None
    tiaojian = " WHERE 1=1"
    canshu = []
    if zhi_biao_lei_xing:
        tiaojian += " AND zhi_biao_lei_xing = ?"
        canshu.append(zhi_biao_lei_xing)
    if kaishi:
        tiaojian += " AND zhou_qi >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhou_qi <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT xiaoqu_id, SUM(zhi_zhi) AS zhi_zhi_sum, "
        "SUM(shu_liang) AS shu_liang_sum "
        "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
        "GROUP BY xiaoqu_id ORDER BY zhi_zhi_sum DESC",
        canshu,
    ).fetchall()
    out = []
    for i, r in enumerate(rows, 1):
        out.append({
            "pai_ming": i,
            "xiaoqu_id": r["xiaoqu_id"],
            "xiaoqu_ming": common_service.dao_xiaoqu_ming_ci(
                conn, r["xiaoqu_id"]),
            "zhi_zhi_sum": common_service.huan_suan_lv(r["zhi_zhi_sum"]),
            "shu_liang_sum": r["shu_liang_sum"],
        })
    return out


def su_kecheng_pai_ming(conn, zhi_biao_lei_xing, kaishi, jieshu):
    # 课程排名：各课程该指标的合计
    if zhi_biao_lei_xing not in ("ying_shou", "ke_xiao", "dao_fang",
                                 "zhuan_hua", "xu_fei", "tui_fei"):
        return None
    tiaojian = " WHERE 1=1"
    canshu = []
    if zhi_biao_lei_xing:
        tiaojian += " AND zhi_biao_lei_xing = ?"
        canshu.append(zhi_biao_lei_xing)
    if kaishi:
        tiaojian += " AND zhou_qi >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhou_qi <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT kecheng_id, SUM(zhi_zhi) AS zhi_zhi_sum, "
        "SUM(shu_liang) AS shu_liang_sum "
        "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
        "GROUP BY kecheng_id ORDER BY zhi_zhi_sum DESC",
        canshu,
    ).fetchall()
    out = []
    for i, r in enumerate(rows, 1):
        out.append({
            "pai_ming": i,
            "kecheng_id": r["kecheng_id"],
            "kecheng_ming": common_service.dao_kecheng_ming_ci(
                conn, r["kecheng_id"]),
            "zhi_zhi_sum": common_service.huan_suan_lv(r["zhi_zhi_sum"]),
            "shu_liang_sum": r["shu_liang_sum"],
        })
    return out


def su_qudao_pai_ming(conn, zhi_biao_lei_xing, kaishi, jieshu):
    # 渠道排名：各渠道该指标的合计
    if zhi_biao_lei_xing not in ("ying_shou", "ke_xiao", "dao_fang",
                                 "zhuan_hua", "xu_fei", "tui_fei"):
        return None
    tiaojian = " WHERE 1=1"
    canshu = []
    if zhi_biao_lei_xing:
        tiaojian += " AND zhi_biao_lei_xing = ?"
        canshu.append(zhi_biao_lei_xing)
    if kaishi:
        tiaojian += " AND zhou_qi >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhou_qi <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT qudao_id, SUM(zhi_zhi) AS zhi_zhi_sum, "
        "SUM(shu_liang) AS shu_liang_sum "
        "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
        "GROUP BY qudao_id ORDER BY zhi_zhi_sum DESC",
        canshu,
    ).fetchall()
    out = []
    for i, r in enumerate(rows, 1):
        out.append({
            "pai_ming": i,
            "qudao_id": r["qudao_id"],
            "qudao_ming": common_service.dao_qudao_ming_ci(
                conn, r["qudao_id"]),
            "zhi_zhi_sum": common_service.huan_suan_lv(r["zhi_zhi_sum"]),
            "shu_liang_sum": r["shu_liang_sum"],
        })
    return out
