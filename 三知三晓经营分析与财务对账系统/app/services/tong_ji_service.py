from app.services import common_service


def su_huan_bi(conn, zhi_biao_lei_xing, kaishi, jieshu, xiaoqu_id):
    # 环比：本期合计与上期合计对比，算变化百分比
    if zhi_biao_lei_xing not in ("ying_shou", "ke_xiao", "dao_fang",
                                 "zhuan_hua", "xu_fei", "tui_fei"):
        return None
    if not kaishi or not jieshu:
        return None
    import datetime
    d1 = common_service.dao_ri_qi(kaishi)
    d2 = common_service.dao_ri_qi(jieshu)
    if not d1 or not d2:
        return None
    # 上期 = 本期往前推一个等长区间
    tiao_jian_benqi = " WHERE 1=1"
    canshu_benqi = []
    tiao_jian_shangqi = " WHERE 1=1"
    canshu_shangqi = []
    if zhi_biao_lei_xing:
        tiao_jian_benqi += " AND zhi_biao_lei_xing = ?"
        canshu_benqi.append(zhi_biao_lei_xing)
        tiao_jian_shangqi += " AND zhi_biao_lei_xing = ?"
        canshu_shangqi.append(zhi_biao_lei_xing)
    tiao_jian_benqi += " AND zhou_qi >= ? AND zhou_qi <= ?"
    canshu_benqi.extend([kaishi, jieshu])
    tiao_jian_shangqi += " AND zhou_qi >= ? AND zhou_qi <= ?"
    canshu_shangqi.extend([
        (d1 - (d2 - d1)).strftime("%Y-%m-%d"), kaishi])
    if xiaoqu_id:
        tiao_jian_benqi += " AND xiaoqu_id = ?"
        canshu_benqi.append(xiaoqu_id)
        tiao_jian_shangqi += " AND xiaoqu_id = ?"
        canshu_shangqi.append(xiaoqu_id)
    benqi = conn.execute(
        "SELECT COALESCE(SUM(zhi_zhi),0) AS s FROM "
        "(SELECT * FROM kanban_data" + tiao_jian_benqi + ")",
        canshu_benqi,
    ).fetchone()["s"]
    shangqi = conn.execute(
        "SELECT COALESCE(SUM(zhi_zhi),0) AS s FROM "
        "(SELECT * FROM kanban_data" + tiao_jian_shangqi + ")",
        canshu_shangqi,
    ).fetchone()["s"]
    if not shangqi:
        huan_bi = 0
    else:
        huan_bi = round(
            (float(benqi) - float(shangqi)) / float(shangqi) * 100, 1)
    return {
        "benqi_sum": common_service.huan_suan_lv(benqi),
        "shangqi_sum": common_service.huan_suan_lv(shangqi),
        "huan_bi_lv": huan_bi,
        "zhi_biao_ming": common_service.dao_zhi_biao_ming(
            zhi_biao_lei_xing),
    }


def su_qudao_zhuan_hua_tong_ji(conn, kaishi, jieshu):
    # 渠道转化统计：每个渠道到访数、成交数、转化率
    if not kaishi or not jieshu:
        return None
    dao_fang = conn.execute(
        "SELECT qudao_id, SUM(shu_liang) AS dao_fang_shu "
        "FROM (SELECT * FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'dao_fang' "
        "AND zhou_qi >= ? AND zhou_qi <= ?) "
        "GROUP BY qudao_id",
        (kaishi, jieshu),
    ).fetchall()
    zhuan_hua = conn.execute(
        "SELECT qudao_id, SUM(shu_liang) AS cheng_jiao_shu "
        "FROM (SELECT * FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'zhuan_hua' "
        "AND zhou_qi >= ? AND zhou_qi <= ?) "
        "GROUP BY qudao_id",
        (kaishi, jieshu),
    ).fetchall()
    zhuan_hua_map = {}
    for r in zhuan_hua:
        zhuan_hua_map[r["qudao_id"]] = r["cheng_jiao_shu"]
    out = []
    for r in dao_fang:
        qudao_id = r["qudao_id"]
        dao_fang_shu = r["dao_fang_shu"] or 0
        cheng_jiao_shu = zhuan_hua_map.get(qudao_id, 0) or 0
        if dao_fang_shu:
            lv = round(float(cheng_jiao_shu) / float(dao_fang_shu)
                      * 100, 1)
        else:
            lv = 0
        out.append({
            "qudao_id": qudao_id,
            "qudao_ming": common_service.dao_qudao_ming_ci(
                conn, qudao_id),
            "dao_fang_shu": dao_fang_shu,
            "cheng_jiao_shu": cheng_jiao_shu,
            "zhuan_hua_lv": lv,
        })
    out.sort(key=lambda x: x["zhuan_hua_lv"], reverse=True)
    return out


def su_tui_fei_by_xiaoqu(conn, kaishi, jieshu):
    # 退费按校区统计：每个校区退了多少笔、多少钱
    if not kaishi or not jieshu:
        return None
    rows = conn.execute(
        "SELECT t.xiaoqu_id, COUNT(*) AS tiao_shu, "
        "SUM(t.tui_fei_jin_e) AS jin_e_sum "
        "FROM tuifei_shenqing t "
        "WHERE t.shen_qing_shijian >= ? AND t.shen_qing_shijian <= ? "
        "GROUP BY t.xiaoqu_id ORDER BY jin_e_sum DESC",
        (kaishi, jieshu),
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "xiaoqu_id": r["xiaoqu_id"],
            "xiaoqu_ming": common_service.dao_xiaoqu_ming_ci(
                conn, r["xiaoqu_id"]),
            "tiao_shu": r["tiao_shu"],
            "jin_e_sum": common_service.huan_suan_lv(r["jin_e_sum"]),
        })
    return out


def su_duizhang_by_xiaoqu(conn, kaishi, jieshu):
    # 对账按校区统计：各校区长款、短款、漏单数
    if not kaishi or not jieshu:
        return None
    rows = conn.execute(
        "SELECT d.xiaoqu_id, "
        "COUNT(DISTINCT d.id) AS dz_shu, "
        "COALESCE(SUM(d.chang_kuan_hui_jia),0) AS chang_sum, "
        "COALESCE(SUM(d.duan_kuan_hui_jia),0) AS duan_sum "
        "FROM duizhang d "
        "WHERE d.duizhang_ri_qi >= ? AND d.duizhang_ri_qi <= ? "
        "GROUP BY d.xiaoqu_id ORDER BY chang_sum DESC",
        (kaishi, jieshu),
    ).fetchall()
    out = []
    for r in rows:
        out.append({
            "xiaoqu_id": r["xiaoqu_id"],
            "xiaoqu_ming": common_service.dao_xiaoqu_ming_ci(
                conn, r["xiaoqu_id"]),
            "dz_shu": r["dz_shu"],
            "chang_sum": common_service.huan_suan_lv(r["chang_sum"]),
            "duan_sum": common_service.huan_suan_lv(r["duan_sum"]),
        })
    return out


def su_xueyuan_dao_fang_tong_ji(conn, kaishi, jieshu):
    # 到访与学员数统计：到访总量、成交总量、总体转化率
    if not kaishi or not jieshu:
        return None
    dao_fang = conn.execute(
        "SELECT COALESCE(SUM(shu_liang),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'dao_fang' "
        "AND zhou_qi >= ? AND zhou_qi <= ?",
        (kaishi, jieshu),
    ).fetchone()["s"]
    cheng_jiao = conn.execute(
        "SELECT COALESCE(SUM(shu_liang),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'zhuan_hua' "
        "AND zhou_qi >= ? AND zhou_qi <= ?",
        (kaishi, jieshu),
    ).fetchone()["s"]
    if dao_fang:
        lv = round(float(cheng_jiao) / float(dao_fang) * 100, 1)
    else:
        lv = 0
    return {
        "dao_fang_sum": dao_fang,
        "cheng_jiao_sum": cheng_jiao,
        "zhuan_hua_lv": lv,
    }
