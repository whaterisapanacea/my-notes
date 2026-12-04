from fastapi import APIRouter, Request

from app import db
from app.common import fen_ye, dingdan_hui_ying

router = APIRouter(prefix="/zhifu")


@router.get("/list")
def lie_biao(request: Request, liushui_hao: str = "", dingdan_hao: str = "",
             zhifu_fangshi: str = "", kaishi: str = "", jieshu: str = "",
             ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if liushui_hao:
            tiaojian += " AND liushui_hao LIKE ?"
            canshu.append("%" + liushui_hao + "%")
        if dingdan_hao:
            tiaojian += " AND dingdan_hao LIKE ?"
            canshu.append("%" + dingdan_hao + "%")
        if zhifu_fangshi:
            tiaojian += " AND zhifu_fangshi = ?"
            canshu.append(zhifu_fangshi)
        if kaishi:
            tiaojian += " AND zhifu_shijian >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND zhifu_shijian <= ?"
            canshu.append(jieshu)
        rows, zong = fen_ye(conn, "SELECT * FROM zhifu_liushui", tiaojian,
                            canshu, ye, da_xiao)
        for row in rows:
            row["dingdan"] = dingdan_hui_ying(conn, row["dingdan_id"])
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/tongji")
def tong_ji(request: Request, kaishi: str = "", jieshu: str = "",
            zhifu_fangshi: str = ""):
    # 按支付方式汇总金额和笔数，日报和看板都用得上
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if kaishi:
            tiaojian += " AND zhifu_shijian >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND zhifu_shijian <= ?"
            canshu.append(jieshu)
        if zhifu_fangshi:
            tiaojian += " AND zhifu_fangshi = ?"
            canshu.append(zhifu_fangshi)
        rows = conn.execute(
            "SELECT zhifu_fangshi, COUNT(*) AS bi_shu, "
            "SUM(jin_e) AS jin_e_sum FROM "
            "(SELECT * FROM zhifu_liushui" + tiaojian + ") "
            "GROUP BY zhifu_fangshi ORDER BY jin_e_sum DESC",
            canshu,
        ).fetchall()
        zong_jin_e = conn.execute(
            "SELECT COALESCE(SUM(jin_e),0) AS s FROM "
            "(SELECT * FROM zhifu_liushui" + tiaojian + ")",
            canshu,
        ).fetchone()["s"]
        zong_bi_shu = conn.execute(
            "SELECT COUNT(*) AS n FROM (SELECT * FROM zhifu_liushui"
            + tiaojian + ")", canshu
        ).fetchone()["n"]
        return {
            "lie_biao": list(rows),
            "zong_jin_e": zong_jin_e,
            "zong_bi_shu": zong_bi_shu,
        }
    finally:
        conn.close()

from app.services import zhifu_service

@router.get("/byfangshi")
def zhifu_by_fangshi(request: Request, kaishi: str = "", jieshu: str = ""):
    # 按支付方式汇总
    conn = db.get_conn()
    try:
        data = zhifu_service.zhifu_tong_ji_by_fangshi(conn, kaishi, jieshu)
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/byri")
def zhifu_by_ri(request: Request, kaishi: str = "", jieshu: str = ""):
    # 按日汇总支付金额
    conn = db.get_conn()
    try:
        rows = zhifu_service.zhifu_tong_ji_by_ri(conn, kaishi, jieshu)
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()