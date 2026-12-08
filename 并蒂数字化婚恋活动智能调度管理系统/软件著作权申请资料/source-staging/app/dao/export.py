# -*- coding: utf-8 -*-
"""导出查询：把报名表和签到表拉成一行行文本，导出给 Excel 用。"""


def bao_ming_csv(conn, kai_shi="", jie_shu=""):
    """报名台账导出：筛选后全量导出，不带分页。"""
    sql = ("SELECT b.xing_ming, b.xing_bie, b.nian_ling, b.dian_hua,"
           " b.zhi_ye, b.cheng_shi, b.yao_qiu, b.bao_ming_shijian,"
           " b.shen_he, zt.ming_cheng AS zhuan_chao,"
           " hd.ming_cheng AS huo_dong"
           " FROM bao_ming b"
           " LEFT JOIN zhuan_chang zt ON zt.id = b.zhuan_chao_id"
           " LEFT JOIN huo_dong hd ON hd.id = b.huo_dong_id"
           " WHERE 1 = 1")
    params = []
    if kai_shi:
        sql += " AND b.bao_ming_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND b.bao_ming_shijian <= ?"
        params.append(jie_shu)
    sql += " ORDER BY b.bao_ming_shijian DESC"
    rows = conn.execute(sql, params).fetchall()
    return rows


def qian_dao_csv(conn, kai_shi="", jie_shu=""):
    """签到台账导出。"""
    sql = ("SELECT q.bian_hao, b.xing_ming, b.xing_bie, b.dian_hua,"
           " q.qian_dao_shijian, q.fang_shi, q.zhuang_tai,"
           " hd.ming_cheng AS huo_dong"
           " FROM qian_dao q JOIN bao_ming b ON b.id = q.bao_ming_id"
           " LEFT JOIN huo_dong hd ON hd.id = q.huo_dong_id"
           " WHERE 1 = 1")
    params = []
    if kai_shi:
        sql += " AND q.qian_dao_shijian >= ?"
        params.append(kai_shi)
    if jie_shu:
        sql += " AND q.qian_dao_shijian <= ?"
        params.append(jie_shu)
    sql += " ORDER BY q.qian_dao_shijian DESC"
    return conn.execute(sql, params).fetchall()
