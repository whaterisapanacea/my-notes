from app import db


def cha_xun_kanban_by_lei_xing(conn, zhi_biao_lei_xing, ye, da_xiao):
    # 按指标类型分页查看板数据
    tiaojian = " WHERE 1=1"
    canshu = []
    if zhi_biao_lei_xing:
        tiaojian += " AND zhi_biao_lei_xing = ?"
        canshu.append(zhi_biao_lei_xing)
    tong_ji = conn.execute(
        "SELECT COUNT(*) AS n FROM (SELECT * FROM kanban_data"
        + tiaojian + ")", canshu
    ).fetchone()["n"]
    kai_shi = (ye - 1) * da_xiao
    rows = conn.execute(
        "SELECT * FROM (SELECT * FROM kanban_data" + tiaojian + ") "
        "ORDER BY zhou_qi DESC LIMIT ? OFFSET ?",
        canshu + [da_xiao, kai_shi],
    ).fetchall()
    return [dict(r) for r in rows], tong_ji


def cha_xun_kanban_by_zhou_qi(conn, zhou_qi):
    # 查某一天的全部指标，看板按日下钻用
    rows = conn.execute(
        "SELECT * FROM kanban_data WHERE zhou_qi = ? "
        "ORDER BY zhi_biao_lei_xing",
        (zhou_qi,),
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_kanban_sum_by_lei_xing(conn, zhi_biao_lei_xing):
    # 某指标合计，看板大数字用
    row = conn.execute(
        "SELECT COALESCE(SUM(zhi_zhi),0) AS s, "
        "COALESCE(SUM(shu_liang),0) AS l FROM kanban_data "
        "WHERE zhi_biao_lei_xing = ?",
        (zhi_biao_lei_xing,),
    ).fetchone()
    return row["s"], row["l"]


def shu_ru_kanban(conn, zhou_qi, xiaoqu_id, kecheng_id, qudao_id,
                  dingdan_id, zhi_biao_lei_xing, zhi_zhi, shu_liang):
    # 新增一条看板数据
    conn.execute(
        "INSERT INTO kanban_data (zhou_qi, xiaoqu_id, kecheng_id, "
        "qudao_id, dingdan_id, zhi_biao_lei_xing, zhi_zhi, "
        "shu_liang) VALUES (?,?,?,?,?,?,?,?)",
        (zhou_qi, xiaoqu_id, kecheng_id, qudao_id, dingdan_id,
         zhi_biao_lei_xing, zhi_zhi, shu_liang),
    )


def shan_chu_kanban(conn, id):
    # 删除一条看板数据
    conn.execute("DELETE FROM kanban_data WHERE id = ?", (id,))
