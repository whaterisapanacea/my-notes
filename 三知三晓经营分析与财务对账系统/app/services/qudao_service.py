from app.services import common_service


def qudao_guan_lian_dingdan(conn, qudao_id):
    # 渠道关联的订单数，删除前判断用
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM dingdan WHERE qudao_id = ?",
        (qudao_id,),
    ).fetchone()
    return row["n"]


def qudao_zhuan_hua_lv(conn, qudao_id, kaishi, jieshu):
    # 渠道转化率：成交数 / 到访数
    if not kaishi or not jieshu:
        return 0
    dao_fang = conn.execute(
        "SELECT COALESCE(SUM(shu_liang),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'dao_fang' "
        "AND qudao_id = ? AND zhou_qi >= ? AND zhou_qi <= ?",
        (qudao_id, kaishi, jieshu),
    ).fetchone()["s"]
    zhuan_hua = conn.execute(
        "SELECT COALESCE(SUM(shu_liang),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'zhuan_hua' "
        "AND qudao_id = ? AND zhou_qi >= ? AND zhou_qi <= ?",
        (qudao_id, kaishi, jieshu),
    ).fetchone()["s"]
    if not dao_fang:
        return 0
    return round(float(zhuan_hua) / float(dao_fang) * 100, 1)


def qudao_hui_zong(conn):
    # 渠道汇总：渠道数、各渠道订单数合计
    rows = conn.execute(
        "SELECT COUNT(*) AS qudao_shu FROM qudao"
    ).fetchone()
    dan_shu = conn.execute(
        "SELECT COUNT(*) AS n FROM dingdan"
    ).fetchone()["n"]
    return {
        "qudao_shu": rows["qudao_shu"],
        "dingdan_shu": dan_shu,
    }


def qudao_pai_ming_by_dingdan(conn, kaishi, jieshu):
    # 渠道按订单数排名，效果对比用
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND xiaDan_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND xiaDan_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT qudao_id, COUNT(*) AS dan_shu "
        "FROM (SELECT * FROM dingdan" + tiaojian + ") "
        "GROUP BY qudao_id ORDER BY dan_shu DESC",
        canshu,
    ).fetchall()
    out = []
    for i, r in enumerate(rows, 1):
        out.append({
            "pai_ming": i,
            "qudao_id": r["qudao_id"],
            "qudao_ming": common_service.dao_qudao_ming_ci(
                conn, r["qudao_id"]),
            "dan_shu": r["dan_shu"],
        })
    return out
