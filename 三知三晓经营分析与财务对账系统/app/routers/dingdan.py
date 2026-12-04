from fastapi import APIRouter, Request

from app import db
from app.common import fen_ye, xiaoqu_ming_ci, kecheng_ming_ci, qudao_ming_ci

router = APIRouter(prefix="/dingdan")


@router.get("/list")
def lie_biao(request: Request, dingdan_hao: str = "", xiaoqu_id: int = 0,
             kecheng_id: int = 0, qudao_id: int = 0, kaishi: str = "",
             jieshu: str = "", zhuang_tai: str = "", ye: int = 1,
             da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if dingdan_hao:
            tiaojian += " AND dingdan_hao LIKE ?"
            canshu.append("%" + dingdan_hao + "%")
        if xiaoqu_id:
            tiaojian += " AND xiaoqu_id = ?"
            canshu.append(xiaoqu_id)
        if kecheng_id:
            tiaojian += " AND kecheng_id = ?"
            canshu.append(kecheng_id)
        if qudao_id:
            tiaojian += " AND qudao_id = ?"
            canshu.append(qudao_id)
        if kaishi:
            tiaojian += " AND xiaDan_shijian >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND xiaDan_shijian <= ?"
            canshu.append(jieshu)
        if zhuang_tai:
            tiaojian += " AND zhuang_tai = ?"
            canshu.append(zhuang_tai)
        rows, zong = fen_ye(conn, "SELECT * FROM dingdan", tiaojian,
                            canshu, ye, da_xiao)
        for row in rows:
            row["xiaoqu_ming"] = xiaoqu_ming_ci(conn, row["xiaoqu_id"])
            row["kecheng_ming"] = kecheng_ming_ci(conn, row["kecheng_id"])
            row["qudao_ming"] = qudao_ming_ci(conn, row["qudao_id"])
        return {"lie_biao": rows, "zong": zong, "ye": ye,
                "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/tongji")
def tong_ji(request: Request, kaishi: str = "", jieshu: str = "",
            xiaoqu_id: int = 0):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if kaishi:
            tiaojian += " AND xiaDan_shijian >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND xiaDan_shijian <= ?"
            canshu.append(jieshu)
        if xiaoqu_id:
            tiaojian += " AND xiaoqu_id = ?"
            canshu.append(xiaoqu_id)
        zong_jin_e = conn.execute(
            "SELECT COALESCE(SUM(jin_e),0) AS s "
            "FROM (SELECT * FROM dingdan" + tiaojian + ")",
            canshu,
        ).fetchone()["s"]
        zong_shu = conn.execute(
            "SELECT COUNT(*) AS n FROM (SELECT * FROM dingdan"
            + tiaojian + ")", canshu
        ).fetchone()["n"]
        by_xiaoqu = conn.execute(
            "SELECT xiaoqu_id, COUNT(*) AS dan_shu, "
            "SUM(jin_e) AS jin_e FROM (SELECT * FROM dingdan"
            + tiaojian + ") GROUP BY xiaoqu_id ORDER BY jin_e DESC",
            canshu,
        ).fetchall()
        return {
            "zong_jin_e": zong_jin_e,
            "zong_shu": zong_shu,
            "by_xiaoqu": list(by_xiaoqu),
        }
    finally:
        conn.close()

from app.services import dingdan_service

@router.get("/byxiaoqu")
def dingdan_by_xiaoqu(request: Request, kaishi: str = "", jieshu: str = ""):
    # 按校区汇总订单
    conn = db.get_conn()
    try:
        rows = dingdan_service.dingdan_tong_ji_by_xiaoqu(conn, kaishi, jieshu)
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()


@router.get("/bykecheng")
def dingdan_by_kecheng(request: Request, kaishi: str = "", jieshu: str = ""):
    # 按课程汇总订单
    conn = db.get_conn()
    try:
        rows = dingdan_service.dingdan_tong_ji_by_kecheng(conn, kaishi, jieshu)
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()


@router.get("/byqudao")
def dingdan_by_qudao(request: Request, kaishi: str = "", jieshu: str = ""):
    # 按渠道汇总订单
    conn = db.get_conn()
    try:
        rows = dingdan_service.dingdan_tong_ji_by_qudao(conn, kaishi, jieshu)
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()


@router.get("/yue")
def dingdan_yue_tong_ji(request: Request, kaishi: str = "", jieshu: str = ""):
    # 按月汇总订单金额
    conn = db.get_conn()
    try:
        rows = dingdan_service.dingdan_yue_tong_ji(conn, kaishi, jieshu)
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()