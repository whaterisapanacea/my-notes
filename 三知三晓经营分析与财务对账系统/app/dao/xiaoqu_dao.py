from app import db


def cha_xun_xiaoqu_all(conn):
    # 查全部校区，下拉框用
    rows = conn.execute(
        "SELECT id, ming_cheng FROM xiaoqu ORDER BY id"
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_kecheng_all(conn):
    # 查全部课程，下拉框用
    rows = conn.execute(
        "SELECT id, ming_cheng FROM kecheng ORDER BY id"
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_qudao_all(conn):
    # 查全部渠道，下拉框用
    rows = conn.execute(
        "SELECT id, ming_cheng FROM qudao ORDER BY id"
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_xiaoqu_by_zhuang_tai(conn, zhuang_tai):
    # 按状态查校区
    rows = conn.execute(
        "SELECT id, ming_cheng FROM xiaoqu WHERE zhuang_tai = ? "
        "ORDER BY id",
        (zhuang_tai,),
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_kecheng_by_lei_bie(conn, lei_bie):
    # 按类别查课程
    rows = conn.execute(
        "SELECT id, ming_cheng FROM kecheng WHERE lei_bie = ? "
        "ORDER BY id",
        (lei_bie,),
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_xiaoqu_by_id(conn, xiaoqu_id):
    # 按 ID 查单个校区
    row = conn.execute(
        "SELECT * FROM xiaoqu WHERE id = ?", (xiaoqu_id,)
    ).fetchone()
    return dict(row) if row else None


def cha_xun_kecheng_by_id(conn, kecheng_id):
    # 按 ID 查单个课程
    row = conn.execute(
        "SELECT * FROM kecheng WHERE id = ?", (kecheng_id,)
    ).fetchone()
    return dict(row) if row else None


def shan_chu_xiaoqu(conn, xiaoqu_id):
    # 删除校区，调用方先校验过状态和关联订单
    conn.execute("DELETE FROM xiaoqu WHERE id = ?", (xiaoqu_id,))


def shan_chu_kecheng(conn, kecheng_id):
    # 删除课程，调用方先校验过关联订单
    conn.execute("DELETE FROM kecheng WHERE id = ?", (kecheng_id,))
