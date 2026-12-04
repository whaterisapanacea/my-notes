from app import db


def cha_xun_dingdan_by_hao(conn, dingdan_hao):
    # 按订单号模糊查订单，列表页用
    rows = conn.execute(
        "SELECT * FROM dingdan WHERE dingdan_hao LIKE ? "
        "ORDER BY id DESC",
        ("%" + dingdan_hao + "%",),
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_dingdan_by_xiaoqu(conn, xiaoqu_id, ye, da_xiao):
    # 按校区分页查订单
    tong_ji = conn.execute(
        "SELECT COUNT(*) AS n FROM dingdan WHERE xiaoqu_id = ?",
        (xiaoqu_id,),
    ).fetchone()["n"]
    kai_shi = (ye - 1) * da_xiao
    rows = conn.execute(
        "SELECT * FROM dingdan WHERE xiaoqu_id = ? "
        "ORDER BY id DESC LIMIT ? OFFSET ?",
        (xiaoqu_id, da_xiao, kai_shi),
    ).fetchall()
    return [dict(r) for r in rows], tong_ji


def cha_xun_zhifu_by_dingdan(conn, dingdan_id):
    # 查某订单的全部支付流水
    rows = conn.execute(
        "SELECT * FROM zhifu_liushui WHERE dingdan_id = ? "
        "ORDER BY id",
        (dingdan_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_zhifu_by_fangshi(conn, zhifu_fangshi, ye, da_xiao):
    # 按支付方式分页查流水
    tiaojian = " WHERE 1=1"
    canshu = []
    if zhifu_fangshi:
        tiaojian += " AND zhifu_fangshi = ?"
        canshu.append(zhifu_fangshi)
    tong_ji = conn.execute(
        "SELECT COUNT(*) AS n FROM (SELECT * FROM zhifu_liushui"
        + tiaojian + ")", canshu
    ).fetchone()["n"]
    kai_shi = (ye - 1) * da_xiao
    rows = conn.execute(
        "SELECT * FROM (SELECT * FROM zhifu_liushui" + tiaojian + ") "
        "ORDER BY id DESC LIMIT ? OFFSET ?",
        canshu + [da_xiao, kai_shi],
    ).fetchall()
    return [dict(r) for r in rows], tong_ji


def dao_dingdan_jin_e_by_id(conn, dingdan_id):
    # 查订单金额，校验退费、开票金额上限用
    row = conn.execute(
        "SELECT jin_e FROM dingdan WHERE id = ?", (dingdan_id,)
    ).fetchone()
    return row["jin_e"] if row else None


def dao_dingdan_xue_yuan_by_id(conn, dingdan_id):
    # 查学员名，退费申请带出用
    row = conn.execute(
        "SELECT xueyuan FROM dingdan WHERE id = ?", (dingdan_id,)
    ).fetchone()
    return row["xueyuan"] if row else ""
