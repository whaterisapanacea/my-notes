def fen_ye(conn, neibu, tiaojian, params, ye, da_xiao, order_by="id DESC"):
    # 分页查询：neibu 是完整子查询（如 SELECT * FROM xiaoqu），
    # tiaojian 是 WHERE 条件（如 " WHERE 1=1 AND ..."）
    tong_ji = conn.execute(
        "SELECT COUNT(*) AS n FROM (" + neibu + tiaojian + ")", params
    ).fetchone()["n"]
    kai_shi = (ye - 1) * da_xiao
    rows = conn.execute(
        "SELECT * FROM (" + neibu + tiaojian + ") ORDER BY " + order_by
        + " LIMIT ? OFFSET ?",
        params + [da_xiao, kai_shi],
    ).fetchall()
    # sqlite3.Row 不能赋值补充字段，统一转成 dict
    return [dict(r) for r in rows], tong_ji


def xiaoqu_ming_ci(conn, xiaoqu_id):
    if not xiaoqu_id:
        return ""
    row = conn.execute(
        "SELECT ming_cheng FROM xiaoqu WHERE id = ?", (xiaoqu_id,)
    ).fetchone()
    return row["ming_cheng"] if row else ""


def kecheng_ming_ci(conn, kecheng_id):
    if not kecheng_id:
        return ""
    row = conn.execute(
        "SELECT ming_cheng FROM kecheng WHERE id = ?", (kecheng_id,)
    ).fetchone()
    return row["ming_cheng"] if row else ""


def qudao_ming_ci(conn, qudao_id):
    if not qudao_id:
        return ""
    row = conn.execute(
        "SELECT ming_cheng FROM qudao WHERE id = ?", (qudao_id,)
    ).fetchone()
    return row["ming_cheng"] if row else ""


def dingdan_hui_ying(conn, dingdan_id):
    # 把订单流水带出来，列表里直接显示订单号、学员、金额
    if not dingdan_id:
        return None
    return conn.execute(
        "SELECT dingdan_hao, xueyuan, jin_e, zhuang_tai FROM dingdan "
        "WHERE id = ?",
        (dingdan_id,),
    ).fetchone()
