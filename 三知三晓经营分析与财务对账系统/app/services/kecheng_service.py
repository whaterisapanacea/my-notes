from app.services import common_service


def kecheng_chou_jia_lv(conn, kecheng_id):
    # 课程出勤率：课消课时 / 总课时，衡量课程消耗进度
    ke_cheng = conn.execute(
        "SELECT zong_ke_shi FROM kecheng WHERE id = ?", (kecheng_id,)
    ).fetchone()
    if not ke_cheng or not ke_cheng["zong_ke_shi"]:
        return 0
    ke_xiao = conn.execute(
        "SELECT COALESCE(SUM(shu_liang),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'ke_xiao' AND kecheng_id = ?",
        (kecheng_id,),
    ).fetchone()["s"]
    if not ke_xiao:
        return 0
    return round(float(ke_xiao) / float(ke_cheng["zong_ke_shi"]) * 100, 1)


def kecheng_guan_lian_dingdan(conn, kecheng_id):
    # 课程关联的订单数，删除前判断用
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM dingdan WHERE kecheng_id = ?",
        (kecheng_id,),
    ).fetchone()
    return row["n"]


def kecheng_hui_zong(conn):
    # 课程汇总：课程数、各课程订单数合计
    rows = conn.execute(
        "SELECT COUNT(*) AS kecheng_shu FROM kecheng"
    ).fetchone()
    dan_shu = conn.execute(
        "SELECT COUNT(*) AS n FROM dingdan"
    ).fetchone()["n"]
    return {
        "kecheng_shu": rows["kecheng_shu"],
        "dingdan_shu": dan_shu,
    }


def kecheng_pai_ming_by_dingdan(conn, kaishi, jieshu):
    # 课程按订单数排名，热度对比用
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND xiaDan_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND xiaDan_shijian <= ?"
        canshu.append(jieshu)
    rows = conn.execute(
        "SELECT kecheng_id, COUNT(*) AS dan_shu "
        "FROM (SELECT * FROM dingdan" + tiaojian + ") "
        "GROUP BY kecheng_id ORDER BY dan_shu DESC",
        canshu,
    ).fetchall()
    out = []
    for i, r in enumerate(rows, 1):
        out.append({
            "pai_ming": i,
            "kecheng_id": r["kecheng_id"],
            "kecheng_ming": common_service.dao_kecheng_ming_ci(
                conn, r["kecheng_id"]),
            "dan_shu": r["dan_shu"],
        })
    return out
