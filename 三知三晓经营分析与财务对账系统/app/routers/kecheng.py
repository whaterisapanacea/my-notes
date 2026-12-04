from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye

router = APIRouter(prefix="/kecheng")


@router.get("/list")
def lie_biao(request: Request, ming_cheng: str = "", lei_bie: str = "",
             ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if ming_cheng:
            tiaojian += " AND ming_cheng LIKE ?"
            canshu.append("%" + ming_cheng + "%")
        if lei_bie:
            tiaojian += " AND lei_bie = ?"
            canshu.append(lei_bie)
        rows, zong = fen_ye(conn, "SELECT * FROM kecheng", tiaojian, canshu, ye, da_xiao)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/add")
def tian_jia_ke(request: Request, ming_cheng: str = "", lei_bie: str = "",
                dan_jia: float = 0, zong_ke_shi: int = 0,
                shi_yong_xiaoqu: str = ""):
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_kecheng(
            ming_cheng, dan_jia, zong_ke_shi)
        if not ok:
            return {"ok": False, "msg": msg}
        guo = conn.execute(
            "SELECT id FROM kecheng WHERE ming_cheng = ?", (ming_cheng,)
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "课程名称已存在"}
        cur = conn.execute(
            "INSERT INTO kecheng (ming_cheng, lei_bie, dan_jia, "
            "zong_ke_shi, shi_yong_xiaoqu) VALUES (?,?,?,?,?)",
            (ming_cheng, lei_bie, dan_jia, zong_ke_shi, shi_yong_xiaoqu),
        )
        conn.commit()
        return {"ok": True, "msg": "课程已添加", "id": cur.lastrowid}
    finally:
        conn.close()


@router.get("/update")
def geng_gai_ke(request: Request, id: int = 0, ming_cheng: str = "",
                lei_bie: str = "", dan_jia: float = 0,
                zong_ke_shi: int = 0, shi_yong_xiaoqu: str = ""):
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_kecheng(
            ming_cheng, dan_jia, zong_ke_shi)
        if not ok:
            return {"ok": False, "msg": msg}
        guo = conn.execute(
            "SELECT id FROM kecheng WHERE ming_cheng = ? AND id != ?",
            (ming_cheng, id),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "课程名称已被别的课程占用"}
        conn.execute(
            "UPDATE kecheng SET ming_cheng=?, lei_bie=?, dan_jia=?, "
            "zong_ke_shi=?, shi_yong_xiaoqu=? WHERE id=?",
            (ming_cheng, lei_bie, dan_jia, zong_ke_shi,
             shi_yong_xiaoqu, id),
        )
        conn.commit()
        return {"ok": True, "msg": "课程已更新"}
    finally:
        conn.close()


@router.get("/shan_chu")
def shan_chu_ke(request: Request, id: int = 0):
    conn = db.get_conn()
    try:
        hang = conn.execute(
            "SELECT ming_cheng FROM kecheng WHERE id = ?", (id,)
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "课程不存在"}
        guo = conn.execute(
            "SELECT COUNT(*) AS n FROM dingdan WHERE kecheng_id = ?",
            (id,),
        ).fetchone()
        if guo["n"] > 0:
            return {"ok": False, "msg": "该课程还有 " + str(guo["n"])
                    + " 个订单，不能删除"}
        conn.execute("DELETE FROM kecheng WHERE id = ?", (id,))
        conn.commit()
        return {"ok": True, "msg": "课程已删除"}
    finally:
        conn.close()

from app.services import kecheng_service

@router.get("/huizong")
def kecheng_hui_zong(request: Request):
    # 课程汇总
    conn = db.get_conn()
    try:
        data = kecheng_service.kecheng_hui_zong(conn)
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/choujia")
def kecheng_chou_jia_lv(request: Request, kecheng_id: int = 0):
    # 课程出勤率：课消课时 / 总课时
    conn = db.get_conn()
    try:
        if not kecheng_id:
            return {"ok": False, "msg": "缺少课程ID"}
        lv = kecheng_service.kecheng_chou_jia_lv(conn, kecheng_id)
        return {"ok": True, "chou_jia_lv": lv}
    finally:
        conn.close()


@router.get("/paiming")
def kecheng_pai_ming(request: Request, kaishi: str = "", jieshu: str = ""):
    # 课程按订单数排名
    conn = db.get_conn()
    try:
        rows = kecheng_service.kecheng_pai_ming_by_dingdan(conn, kaishi, jieshu)
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()