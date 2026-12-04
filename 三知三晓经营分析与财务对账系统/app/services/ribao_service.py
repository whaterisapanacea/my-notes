from app.services import common_service


def ji_sheng_ri_bao_data(conn, ribao_ri_qi, xiaoqu_id):
    # 按看板数据生成日报：营收、课消、预警数都现算
    if not ribao_ri_qi:
        return None
    ying_shou = conn.execute(
        "SELECT COALESCE(SUM(zhi_zhi),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'ying_shou' "
        "AND zhou_qi = ? AND xiaoqu_id = ?",
        (ribao_ri_qi, xiaoqu_id),
    ).fetchone()["s"]
    ke_xiao = conn.execute(
        "SELECT COALESCE(SUM(zhi_zhi),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'ke_xiao' "
        "AND zhou_qi = ? AND xiaoqu_id = ?",
        (ribao_ri_qi, xiaoqu_id),
    ).fetchone()["s"]
    yu_jing_shu = conn.execute(
        "SELECT COUNT(*) AS n FROM yujing "
        "WHERE fa_xian_shijian = ?",
        (ribao_ri_qi,),
    ).fetchone()["n"]
    dao_fang = conn.execute(
        "SELECT COALESCE(SUM(shu_liang),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'dao_fang' "
        "AND zhou_qi = ? AND xiaoqu_id = ?",
        (ribao_ri_qi, xiaoqu_id),
    ).fetchone()["s"]
    zhuan_hua = conn.execute(
        "SELECT COALESCE(AVG(zhi_zhi),0) AS s FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'zhuan_hua' "
        "AND zhou_qi = ? AND xiaoqu_id = ?",
        (ribao_ri_qi, xiaoqu_id),
    ).fetchone()["s"]
    return {
        "ying_shou": common_service.huan_suan_lv(ying_shou),
        "ke_xiao": common_service.huan_suan_lv(ke_xiao),
        "dao_fang": dao_fang,
        "zhuan_hua": round(zhuan_hua, 1),
        "yu_jing_shu": yu_jing_shu,
    }


def shu_ru_ri_bao(conn, data, ribao_ri_qi, xiaoqu_id):
    # 把日报数据落库，推送时间记当前时间
    import datetime
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    cur = conn.execute(
        "INSERT INTO ribao (ribao_ri_qi, xiaoqu_id, ying_shou, "
        "ke_xiao, yu_jing_shu, tui_song_shijian, zhuang_tai) "
        "VALUES (?,?,?,?,?,?,?)",
        (ribao_ri_qi, xiaoqu_id, data["ying_shou"], data["ke_xiao"],
         data["yu_jing_shu"], now, "已推送"),
    )
    return cur.lastrowid


def ri_bao_hui_zong(conn, kaishi, jieshu):
    # 日报区间汇总：营收合计、课消合计、日报条数
    if not kaishi or not jieshu:
        return None
    row = conn.execute(
        "SELECT COUNT(*) AS ribao_shu, "
        "COALESCE(SUM(ying_shou),0) AS ying_shou_sum, "
        "COALESCE(SUM(ke_xiao),0) AS ke_xiao_sum, "
        "COALESCE(SUM(yu_jing_shu),0) AS yu_jing_sum "
        "FROM ribao WHERE ribao_ri_qi >= ? AND ribao_ri_qi <= ?",
        (kaishi, jieshu),
    ).fetchone()
    return {
        "ribao_shu": row["ribao_shu"],
        "ying_shou_sum": common_service.huan_suan_lv(
            row["ying_shou_sum"]),
        "ke_xiao_sum": common_service.huan_suan_lv(row["ke_xiao_sum"]),
        "yu_jing_sum": row["yu_jing_sum"],
    }


def tui_song_pei_zhi_hui_zong(conn):
    # 推送配置汇总：启用、停用各多少条
    rows = conn.execute(
        "SELECT qiyong, COUNT(*) AS shu FROM tui_song_peizhi "
        "GROUP BY qiyong"
    ).fetchall()
    qiyong = 0
    ting_yong = 0
    for r in rows:
        if r["qiyong"]:
            qiyong = r["shu"]
        else:
            ting_yong = r["shu"]
    return {"qiyong": qiyong, "ting_yong": ting_yong}
