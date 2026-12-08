# -*- coding: utf-8 -*-
"""签到管理的数据访问。"""
from app.common import now_str


def _cha_xun_sql(ming_zi="", huo_dong_id="", zhuan_chao_id="",
                 zhuang_tai="", kai_shi="", jie_shu=""):
    """拼签到列表查询条件，条件传空串就表示不筛这一项。"""
    sql = ("SELECT q.*, b.xing_ming, b.xing_bie, b.dian_hua,"
           " hd.ming_cheng AS huo_dong_ming_cheng,"
           " zt.ming_cheng AS zhuan_chao_ming_cheng"
           " FROM qian_dao q"
           " JOIN bao_ming b ON b.id = q.bao_ming_id"
           " LEFT JOIN huo_dong hd ON hd.id = q.huo_dong_id"
           " LEFT JOIN zhuan_chang zt ON zt.id = q.zhuan_chao_id"
           " WHERE 1 = 1")
    params = []
    if ming_zi:
        sql += " AND b.xing_ming LIKE ?"
        params.append("%" + ming_zi + "%")
    if huo_dong_id:
        sql += " AND q.huo_dong_id = ?"
        params.append(huo_dong_id)
    if zhuan_chao_id:
        sql += " AND q.zhuan_chao_id = ?"
        params.append(zhuan_chao_id)
    if zhuang_tai:
        sql += " AND q.zhuang_tai = ?"
        params.append(zhuang_tai)
    if kai_shi:
        sql += " AND q.qian_dao_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND q.qian_dao_shijian <= ?"
        params.append(jie_shu)
    return sql, params


def cha_xun_lie_biao(conn, ming_zi="", huo_dong_id="", zhuan_chao_id="",
                     zhuang_tai="", kai_shi="", jie_shu="", ye=1,
                     da_xiao=10):
    sql, params = _cha_xun_sql(ming_zi, huo_dong_id, zhuan_chao_id,
                               zhuang_tai, kai_shi, jie_shu)
    zong = conn.execute(
        "SELECT COUNT(*) AS n FROM (" + sql + ")", params
    ).fetchone()["n"]
    sql += " ORDER BY q.id DESC LIMIT ? OFFSET ?"
    params += [da_xiao, (ye - 1) * da_xiao]
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows], zong


def cha_xun_xiang_qing(conn, qd_id):
    row = conn.execute(
        "SELECT q.*, b.xing_ming, b.xing_bie, b.dian_hua,"
        " hd.ming_cheng AS huo_dong_ming_cheng"
        " FROM qian_dao q"
        " JOIN bao_ming b ON b.id = q.bao_ming_id"
        " LEFT JOIN huo_dong hd ON hd.id = q.huo_dong_id"
        " WHERE q.id = ?",
        (qd_id,),
    ).fetchone()
    return dict(row) if row else None


def tian_jia(conn, qd):
    """补一条签到记录，编号按日期流水生成。"""
    bian_hao = "QD" + now_str()[:10].replace("-", "") + \
        str(conn.execute("SELECT COUNT(*) AS n FROM qian_dao").fetchone()["n"] + 1)
    conn.execute(
        "INSERT INTO qian_dao"
        " (bao_ming_id, ming_zi, huo_dong_id, zhuan_chao_id, pai_qi_id,"
        " qian_dao_shijian, fang_shi, zhuang_tai, bian_hao,"
        " chuang_jian_shijian)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (qd.bao_ming_id, qd.ming_zi, qd.huo_dong_id, qd.zhuan_chao_id,
         qd.pai_qi_id, qd.qian_dao_shijian, qd.fang_shi, qd.zhuang_tai,
         bian_hao, now_str()),
    )
    conn.commit()


def geng_gai(conn, qd_id, qd):
    conn.execute(
        "UPDATE qian_dao SET bao_ming_id = ?, ming_zi = ?, huo_dong_id = ?,"
        " zhuan_chao_id = ?, pai_qi_id = ?, qian_dao_shijian = ?,"
        " fang_shi = ?, zhuang_tai = ? WHERE id = ?",
        (qd.bao_ming_id, qd.ming_zi, qd.huo_dong_id, qd.zhuan_chao_id,
         qd.pai_qi_id, qd.qian_dao_shijian, qd.fang_shi, qd.zhuang_tai,
         qd_id),
    )
    conn.commit()


def shan_chu(conn, qd_id):
    """撤销签到：删记录后到场率统计自动跟着变。"""
    conn.execute("DELETE FROM qian_dao WHERE id = ?", (qd_id,))
    conn.commit()


def chao_xun_bao_ming_by_dian_hua(conn, dian_hua):
    """按手机号找报名记录，手动签到时先确认这个人报过名。"""
    row = conn.execute(
        "SELECT id, xing_ming, xing_bie, zhuan_chao_id, huo_dong_id"
        " FROM bao_ming WHERE dian_hua = ?",
        (dian_hua,),
    ).fetchone()
    return dict(row) if row else None


def dao_chang_lv(conn, huo_dong_id=None, zhuan_chao_id=None):
    """到场率 = 已签到人数 / 已通过审核人数，没报名的活动不算。"""
    sql = ("SELECT COUNT(DISTINCT q.bao_ming_id) AS dao_chang,"
           " COUNT(DISTINCT b.id) AS tong_guo"
           " FROM bao_ming b"
           " LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
           " WHERE b.shen_he = 'tongguo'")
    params = []
    if huo_dong_id:
        sql += " AND b.huo_dong_id = ?"
        params.append(huo_dong_id)
    if zhuan_chao_id:
        sql += " AND b.zhuan_chao_id = ?"
        params.append(zhuan_chao_id)
    row = conn.execute(sql, params).fetchone()
    dao_chang = row["dao_chang"] or 0
    tong_guo = row["tong_guo"] or 0
    if tong_guo == 0:
        return 0.0
    return round(dao_chang * 100.0 / tong_guo, 1)

def chao_xun_bian_hao(conn, bian_hao):
    """按签到编号找记录，扫码签到用。"""
    row = conn.execute(
        "SELECT * FROM qian_dao WHERE bian_hao = ?", (bian_hao,)
    ).fetchone()
    return dict(row) if row else None


def geng_gai_bian_hao_tai_tai(conn, qd_id):
    """扫码签到成功：把状态改成已签到并记上时间。"""
    conn.execute(
        "UPDATE qian_dao SET zhuang_tai = 'yi_qiandao',"
        " qian_dao_shijian = ? WHERE id = ?",
        (now_str(), qd_id),
    )
    conn.commit()


def chao_xun_yi_qian_dao(conn, bao_ming_id):
    """这个人是不是已经签过到了，手动签到前先问一句。"""
    row = conn.execute(
        "SELECT id FROM qian_dao WHERE bao_ming_id = ?"
        " AND zhuang_tai = 'yi_qiandao'",
        (bao_ming_id,),
    ).fetchone()
    return row["id"] if row else None