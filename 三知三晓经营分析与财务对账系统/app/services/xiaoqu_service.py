from app.services import common_service


def xiaoqu_jia_fei_yi_shou(conn, xiaoqu_id):
    # 校区关联的订单总额，判断校区能不能删
    row = conn.execute(
        "SELECT COUNT(*) AS n, COALESCE(SUM(jin_e),0) AS s "
        "FROM dingdan WHERE xiaoqu_id = ?",
        (xiaoqu_id,),
    ).fetchone()
    return row["n"], common_service.huan_suan_lv(row["s"])


def xiaoqu_guan_lian_ke_cheng(conn, xiaoqu_ming):
    # 校区名字查重，录入和编辑前都调这个
    row = conn.execute(
        "SELECT id FROM xiaoqu WHERE ming_cheng = ?", (xiaoqu_ming,)
    ).fetchone()
    return row["id"] if row else None


def xiaoqu_hui_zong(conn):
    # 校区汇总：校区数、启用数、关联订单总额
    rows = conn.execute(
        "SELECT COUNT(*) AS xiaoqu_shu, "
        "SUM(CASE WHEN zhuang_tai = '启用' THEN 1 ELSE 0 END) "
        "AS qiyong_shu FROM xiaoqu"
    ).fetchone()
    jin_e = conn.execute(
        "SELECT COALESCE(SUM(d.jin_e),0) AS s FROM dingdan d "
        "LEFT JOIN xiaoqu x ON d.xiaoqu_id = x.id"
    ).fetchone()["s"]
    return {
        "xiaoqu_shu": rows["xiaoqu_shu"],
        "qiyong_shu": rows["qiyong_shu"] or 0,
        "guan_lian_dingdan_jin_e": common_service.huan_suan_lv(jin_e),
    }


def xiaoqu_xue_yuan_shu(conn, xiaoqu_id):
    # 校区在读学员数（按订单数近似），校区对比用
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM dingdan WHERE xiaoqu_id = ?",
        (xiaoqu_id,),
    ).fetchone()
    return row["n"]
