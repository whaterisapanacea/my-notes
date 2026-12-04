from app import db


def cha_xun_duizhang_by_ri_qi(conn, duizhang_ri_qi):
    # 查某天的对账单
    rows = conn.execute(
        "SELECT * FROM duizhang WHERE duizhang_ri_qi = ? "
        "ORDER BY id",
        (duizhang_ri_qi,),
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_chang_duan_kuan_by_duizhang(conn, duizhang_id):
    # 查某对账单的长短款明细
    rows = conn.execute(
        "SELECT * FROM chang_duan_kuan WHERE duizhang_id = ? "
        "ORDER BY id",
        (duizhang_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def cha_xun_lou_dan_by_duizhang(conn, duizhang_id):
    # 查某对账单的漏单明细
    rows = conn.execute(
        "SELECT * FROM lou_dan WHERE duizhang_id = ? ORDER BY id",
        (duizhang_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def shu_ru_chang_duan_kuan(conn, duizhang_id, lei_xing, jin_e,
                          dingdan_id, shuo_ming):
    # 落一条长短款明细
    conn.execute(
        "INSERT INTO chang_duan_kuan (duizhang_id, lei_xing, "
        "jin_e, dingdan_id, shuo_ming) VALUES (?,?,?,?,?)",
        (duizhang_id, lei_xing, jin_e, dingdan_id, shuo_ming),
    )


def shu_ru_lou_dan(conn, duizhang_id, dingdan_id, jin_e, shuo_ming):
    # 落一条漏单明细
    conn.execute(
        "INSERT INTO lou_dan (duizhang_id, dingdan_id, jin_e, "
        "shuo_ming) VALUES (?,?,?,?)",
        (duizhang_id, dingdan_id, jin_e, shuo_ming),
    )


def geng_gai_duizhang_tai_state(conn, duizhang_id, zhuang_tai):
    # 改对账单状态：已处理、待处理之间切换
    conn.execute(
        "UPDATE duizhang SET zhuang_tai = ? WHERE id = ?",
        (zhuang_tai, duizhang_id),
    )
