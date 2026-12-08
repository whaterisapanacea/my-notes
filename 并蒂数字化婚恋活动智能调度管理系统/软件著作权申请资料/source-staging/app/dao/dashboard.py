# -*- coding: utf-8 -*-
"""首页工作台的数据访问：各类待办和最近动态一次拉齐。"""
from app.common import now_str


def dai_shen_he_lie_biao(conn, ye=1, da_xiao=10):
    """待审核报名列表，首页提醒用。"""
    sql = ("SELECT b.id, b.xing_ming, b.xing_bie, b.nian_ling,"
           " b.dian_hua, b.bao_ming_shijian,"
           " zt.ming_cheng AS zhuan_chao_ming_cheng,"
           " hd.ming_cheng AS huo_dong_ming_cheng"
           " FROM bao_ming b"
           " LEFT JOIN zhuan_chang zt ON zt.id = b.zhuan_chao_id"
           " LEFT JOIN huo_dong hd ON hd.id = b.huo_dong_id"
           " WHERE b.shen_he = 'daishenhe'"
           " ORDER BY b.bao_ming_shijian DESC LIMIT ? OFFSET ?")
    rows = conn.execute(sql, [da_xiao, (ye - 1) * da_xiao]).fetchall()
    return [dict(r) for r in rows]


def dai_shen_he_shu(conn):
    sql = ("SELECT COUNT(*) AS n FROM bao_ming"
           " WHERE shen_he = 'daishenhe'")
    return conn.execute(sql).fetchone()["n"]


def jin_ri_qian_dao(conn):
    """今天的签到记录，首页时间线用。"""
    today = now_str()[:10]
    sql = ("SELECT q.id, q.ming_zi, q.qian_dao_shijian, q.fang_shi,"
           " q.bian_hao, hd.ming_cheng AS huo_dong_ming_cheng"
           " FROM qian_dao q"
           " LEFT JOIN huo_dong hd ON hd.id = q.huo_dong_id"
           " WHERE substr(q.qian_dao_shijian, 1, 10) = ?"
           " ORDER BY q.qian_dao_shijian DESC LIMIT 10")
    return [dict(r) for r in conn.execute(sql, [today]).fetchall()]


def zuijin_huo_dong(conn):
    """最近几个报名的活动，首页卡片用。"""
    sql = ("SELECT hd.id, hd.ming_cheng, hd.lei_xing, hd.di_zhi,"
           " hd.kaishi_shijian, hd.jieshu_shijian, hd.fei_yong,"
           " (SELECT COUNT(*) FROM bao_ming b"
           "  WHERE b.huo_dong_id = hd.id AND b.shen_he = 'tongguo')"
           " AS yi_bao_ming"
           " FROM huo_dong hd ORDER BY hd.id DESC LIMIT 6")
    return [dict(r) for r in conn.execute(sql).fetchall()]


def zuijin_zhuan_chang(conn):
    """最近几个专场，首页卡片用。"""
    sql = ("SELECT zt.id, zt.ming_cheng, zt.zhu_ti,"
           " zt.huo_dong_kaishi_shijian, zt.ren_shang_xian_e,"
           " (SELECT COUNT(*) FROM bao_ming b"
           "  WHERE b.zhuan_chao_id = zt.id AND b.shen_he = 'tongguo')"
           " AS yi_bao_ming"
           " FROM zhuan_chang zt ORDER BY zt.id DESC LIMIT 6")
    return [dict(r) for r in conn.execute(sql).fetchall()]


def zong_ji_shu(conn):
    """首页四个大数字：活动数、专场数、报名数、到场数。"""
    huo_dong = conn.execute(
        "SELECT COUNT(*) AS n FROM huo_dong").fetchone()["n"]
    zhuan_chang = conn.execute(
        "SELECT COUNT(*) AS n FROM zhuan_chang").fetchone()["n"]
    bao_ming = conn.execute(
        "SELECT COUNT(*) AS n FROM bao_ming").fetchone()["n"]
    dao_chang = conn.execute(
            "SELECT COUNT(DISTINCT bao_ming_id) AS n FROM qian_dao"
        ).fetchone()["n"]
    return {
        "huo_dong_shu": huo_dong,
        "zhuan_chao_shu": zhuan_chang,
        "bao_ming_shu": bao_ming,
        "dao_chang_shu": dao_chang,
    }


def dai_chu_fa_pai_qi(conn):
    """还没排场次但已经有报名的活动，首页提醒先排期。"""
    sql = ("SELECT hd.id, hd.ming_cheng,"
           " (SELECT COUNT(*) FROM bao_ming b"
           "  WHERE b.huo_dong_id = hd.id AND b.shen_he = 'tongguo')"
           " AS yi_bao_ming"
           " FROM huo_dong hd"
           " WHERE hd.id NOT IN (SELECT DISTINCT huo_dong_id FROM pai_qi)"
           " AND hd.id IN ("
           "  SELECT DISTINCT huo_dong_id FROM bao_ming"
           "  WHERE huo_dong_id IS NOT NULL"
           " )"
           " ORDER BY yi_bao_ming DESC LIMIT 5")
    return [dict(r) for r in conn.execute(sql).fetchall()]


def yi_paipan_dai_qiandao(conn):
    """已排期但还没签到的场次，首页提醒催收到场。"""
    sql = ("SELECT pq.id, pq.zhu_ti, pq.kaishi_shijian, pq.chang_di,"
           " (SELECT COUNT(*) FROM qian_dao q"
           "  WHERE q.pai_qi_id = pq.id AND q.zhuang_tai = 'yi_qiandao')"
           " AS yi_qiandao"
           " FROM pai_qi pq"
           " WHERE pq.zhuang_tai = 'paipanWancheng'"
           " ORDER BY pq.kaishi_shijian LIMIT 5")
    return [dict(r) for r in conn.execute(sql).fetchall()]
