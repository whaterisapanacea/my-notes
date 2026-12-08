# -*- coding: utf-8 -*-
"""人员分组的数据访问。"""
from app.common import now_str


def _cha_xun_sql(ming_cheng="", shu_ying="", lei_xing=""):
    """拼分组列表查询条件，条件传空串就表示不筛这一项。"""
    sql = "SELECT * FROM fen_zu WHERE 1 = 1"
    params = []
    if ming_cheng:
        sql += " AND ming_cheng LIKE ?"
        params.append("%" + ming_cheng + "%")
    if shu_ying:
        sql += " AND shu_ying_id = ?"
        params.append(shu_ying)
    if lei_xing:
        sql += " AND lei_xing = ?"
        params.append(lei_xing)
    return sql, params


def cha_xun_lie_biao(conn, ming_cheng="", shu_ying="", lei_xing="", ye=1, da_xiao=10):
    sql, params = _cha_xun_sql(ming_cheng, shu_ying, lei_xing)
    zong = conn.execute(
        "SELECT COUNT(*) AS n FROM (" + sql + ")", params
    ).fetchone()["n"]
    sql += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params += [da_xiao, (ye - 1) * da_xiao]
    rows = conn.execute(sql, params).fetchall()
    # 顺手带上组内人数，列表页直接显示
    result = []
    for r in rows:
        row = dict(r)
        row["nei_cheng_zhang"] = conn.execute(
            "SELECT COUNT(*) AS n FROM bao_ming WHERE fen_zu_id = ?",
            (row["id"],),
        ).fetchone()["n"]
        result.append(row)
    return result, zong


def cha_xun_xiang_qing(conn, fz_id):
    row = conn.execute("SELECT * FROM fen_zu WHERE id = ?", (fz_id,)).fetchone()
    return dict(row) if row else None


def tian_jia(conn, fz):
    conn.execute(
        "INSERT INTO fen_zu"
        " (ming_cheng, shu_ying_id, shu_ying_lei_xing, lei_xing,"
        " zu_zhang, rong_e, chuang_jian_shijian)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (fz.ming_cheng, fz.shu_ying_id, fz.shu_ying_lei_xing,
         fz.lei_xing, fz.zu_zhang, fz.rong_e, now_str()),
    )
    conn.commit()


def geng_gai(conn, fz_id, fz):
    conn.execute(
        "UPDATE fen_zu SET ming_cheng = ?, shu_ying_id = ?,"
        " shu_ying_lei_xing = ?, lei_xing = ?,"
        " zu_zhang = ?, rong_e = ? WHERE id = ?",
        (fz.ming_cheng, fz.shu_ying_id, fz.shu_ying_lei_xing,
         fz.lei_xing, fz.zu_zhang, fz.rong_e, fz_id),
    )
    conn.commit()


def shan_chu(conn, fz_id):
    """删组前先看一眼里面有没有人，有人不让删。"""
    n = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming WHERE fen_zu_id = ?", (fz_id,)
    ).fetchone()["n"]
    if n > 0:
        return False, "组里还有 " + str(n) + " 个人，先把人移出去再删组"
    conn.execute("DELETE FROM fen_zu WHERE id = ?", (fz_id,))
    conn.commit()
    return True, "分组已删除"


def chao_xun_cheng_yuan(conn, fz_id):
    """拉组员名单，报名、分组、签到信息一起带出来。"""
    rows = conn.execute(
        "SELECT b.id, b.xing_ming, b.xing_bie, b.nian_ling, b.dian_hua,"
        " b.shen_he, q.id AS qian_dao_id, q.zhuang_tai AS qd_zhuang_tai,"
        " q.qian_dao_shijian"
        " FROM bao_ming b LEFT JOIN qian_dao q ON q.bao_ming_id = b.id"
        " WHERE b.fen_zu_id = ? ORDER BY b.id",
        (fz_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def tian_jia_cheng_yuan(conn, fz_id, bao_ming_ids):
    """把人分进组，同一个人已经在别的组里就先退出原来的组。"""
    for bm_id in bao_ming_ids:
        conn.execute("UPDATE bao_ming SET fen_zu_id = ? WHERE id = ?",
                     (fz_id, bm_id))
    conn.commit()


def yi_chu_cheng_yuan(conn, fz_id, bao_ming_ids):
    """把人从组里移出去，分组关系清掉。"""
    for bm_id in bao_ming_ids:
        conn.execute("UPDATE bao_ming SET fen_zu_id = NULL WHERE id = ?",
                     (bm_id,))
    conn.commit()


def chao_xun_ke_xiao_ren_shu(conn, fz_id):
    """组里待审核的人数，分配人员时提示还剩多少名额。"""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming WHERE fen_zu_id = ?"
        " AND shen_he = 'tongguo'",
        (fz_id,),
    ).fetchone()
    return row["n"]

def chao_xun_xiang_qing_by_ming_cheng(conn, ming_cheng, shu_ying_id):
    """按组名和所属对象找分组，自动分组时复用已建的组。"""
    row = conn.execute(
        "SELECT * FROM fen_zu WHERE ming_cheng = ? AND shu_ying_id = ?",
        (ming_cheng, shu_ying_id),
    ).fetchone()
    return dict(row) if row else None