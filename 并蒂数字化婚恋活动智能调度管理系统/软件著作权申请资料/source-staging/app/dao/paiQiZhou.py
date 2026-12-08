# -*- coding: utf-8 -*-
"""本周排期：这一周要跑的场次总览，周会排期用。"""
from datetime import datetime, timedelta

from app.common import now_str


def ben_zhou_pai_qi(conn):
    """本周一到周日的场次，按天分组，组织者周会过排期用。"""
    today = datetime.strptime(now_str()[:10], "%Y-%m-%d")
    zhou_qi = today - timedelta(days=today.weekday())
    zhou_start = zhou_qi.strftime("%Y-%m-%d 00:00:00")
    zhou_end = (zhou_qi + timedelta(days=6)).strftime(
        "%Y-%m-%d 23:59:59")
    sql = ("SELECT pq.id, pq.zhu_ti, pq.kaishi_shijian, pq.jieshu_shijian,"
           " pq.lei_xing, pq.chang_di, pq.zhuang_tai,"
           " hd.ming_cheng AS huo_dong_ming_cheng"
           " FROM pai_qi pq JOIN huo_dong hd ON hd.id = pq.huo_dong_id"
           " WHERE pq.kaishi_shijian >= ? AND pq.kaishi_shijian <= ?"
           " ORDER BY pq.kaishi_shijian")
    rows = conn.execute(sql, [zhou_start, zhou_end]).fetchall()
    tian_map = {}
    for i in range(7):
        day = (zhou_qi + timedelta(days=i)).strftime("%Y-%m-%d")
        tian_map[day] = {"ri": day, "pai_qi": []}
    for r in rows:
        day = r["kaishi_shijian"][:10]
        if day in tian_map:
            tian_map[day]["pai_qi"].append(dict(r))
    return [tian_map[(zhou_qi + timedelta(days=i)).strftime("%Y-%m-%d")]
            for i in range(7)]
