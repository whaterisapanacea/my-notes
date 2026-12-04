from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye

router = APIRouter(prefix="/shuiwu")


@router.get("/list")
def lie_biao(request: Request, shui_zhong: str = "", ye: int = 1,
             da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if shui_zhong:
            tiaojian += " AND shui_zhong LIKE ?"
            canshu.append("%" + shui_zhong + "%")
        rows, zong = fen_ye(conn, "SELECT * FROM shuiwu", tiaojian, canshu, ye, da_xiao)
        for row in rows:
            row["shui_lv_display"] = "{:.0%}".format(row["shui_lv"] or 0)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/add")
def tian_jia_shui(request: Request, shui_zhong: str = "",
                  shui_lv: float = 0, shi_yong_fan_wei: str = "",
                  sheng_xiao_ri_qi: str = ""):
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_shui_wu(
            shui_zhong, shui_lv, sheng_xiao_ri_qi)
        if not ok:
            return {"ok": False, "msg": msg}
        guo = conn.execute(
            "SELECT id FROM shuiwu WHERE shui_zhong = ?",
            (shui_zhong,),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "这个税种已经录入了"}
        cur = conn.execute(
            "INSERT INTO shuiwu (shui_zhong, shui_lv, shi_yong_fan_wei, "
            "sheng_xiao_ri_qi) VALUES (?,?,?,?)",
            (shui_zhong, shui_lv, shi_yong_fan_wei, sheng_xiao_ri_qi),
        )
        conn.commit()
        return {"ok": True, "msg": "税务信息已添加", "id": cur.lastrowid}
    finally:
        conn.close()


@router.get("/update")
def geng_gai_shui(request: Request, id: int = 0, shui_zhong: str = "",
                 shui_lv: float = 0, shi_yong_fan_wei: str = "",
                 sheng_xiao_ri_qi: str = ""):
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_shui_wu(
            shui_zhong, shui_lv, sheng_xiao_ri_qi)
        if not ok:
            return {"ok": False, "msg": msg}
        guo = conn.execute(
            "SELECT id FROM shuiwu WHERE shui_zhong = ? AND id != ?",
            (shui_zhong, id),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "税种名称已被别的记录占用"}
        conn.execute(
            "UPDATE shuiwu SET shui_zhong=?, shui_lv=?, "
            "shi_yong_fan_wei=?, sheng_xiao_ri_qi=? WHERE id=?",
            (shui_zhong, shui_lv, shi_yong_fan_wei, sheng_xiao_ri_qi, id),
        )
        conn.commit()
        return {"ok": True, "msg": "税务信息已更新"}
    finally:
        conn.close()


@router.get("/shan_chu")
def shan_chu_shui(request: Request, id: int = 0):
    conn = db.get_conn()
    try:
        hang = conn.execute(
            "SELECT shui_zhong FROM shuiwu WHERE id = ?", (id,)
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "税务信息不存在"}
        guo = conn.execute(
            "SELECT COUNT(*) AS n FROM fapiao f JOIN shuiwu s "
            "ON f.fapiao_hao IS NOT NULL WHERE s.id = ?",
            (id,),
        ).fetchone()
        conn.execute("DELETE FROM shuiwu WHERE id = ?", (id,))
        conn.commit()
        return {"ok": True, "msg": "税务信息已删除"}
    finally:
        conn.close()

from app.services import shuiwu_service

@router.get("/huizong")
def shui_wu_hui_zong(request: Request):
    # 税务信息汇总
    conn = db.get_conn()
    try:
        data = shuiwu_service.shui_wu_hui_zong(conn)
        return {"ok": True, "data": data}
    finally:
        conn.close()