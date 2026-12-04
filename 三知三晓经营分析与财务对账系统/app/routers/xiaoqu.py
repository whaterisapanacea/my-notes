from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye

router = APIRouter(prefix="/xiaoqu")


@router.get("/list")
def lie_biao(request: Request, ming_cheng: str = "", zhuang_tai: str = "",
             ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if ming_cheng:
            tiaojian += " AND ming_cheng LIKE ?"
            canshu.append("%" + ming_cheng + "%")
        if zhuang_tai:
            tiaojian += " AND zhuang_tai = ?"
            canshu.append(zhuang_tai)
        rows, zong = fen_ye(conn, "SELECT * FROM xiaoqu", tiaojian, canshu, ye, da_xiao)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/add")
def tian_jia_xing(request: Request, ming_cheng: str = "", di_zhi: str = "",
                  lian_xi_ren: str = "", dian_hua: str = "",
                  zhuang_tai: str = "启用"):
    import sqlite3
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_xiaoqu(ming_cheng, dian_hua)
        if not ok:
            return {"ok": False, "msg": msg}
        guo = conn.execute(
            "SELECT id FROM xiaoqu WHERE ming_cheng = ?", (ming_cheng,)
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "校区名称已存在"}
        cur = conn.execute(
            "INSERT INTO xiaoqu (ming_cheng, di_zhi, lian_xi_ren, "
            "dian_hua, zhuang_tai) VALUES (?,?,?,?,?)",
            (ming_cheng, di_zhi, lian_xi_ren, dian_hua, zhuang_tai),
        )
        conn.commit()
        return {"ok": True, "msg": "校区已添加", "id": cur.lastrowid}
    finally:
        conn.close()


@router.get("/update")
def geng_gai_xing(request: Request, id: int = 0, ming_cheng: str = "",
                  di_zhi: str = "", lian_xi_ren: str = "",
                  dian_hua: str = "", zhuang_tai: str = "启用"):
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_xiaoqu(ming_cheng, dian_hua)
        if not ok:
            return {"ok": False, "msg": msg}
        guo = conn.execute(
            "SELECT id FROM xiaoqu WHERE ming_cheng = ? AND id != ?",
            (ming_cheng, id),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "校区名称已被别的校区占用"}
        conn.execute(
            "UPDATE xiaoqu SET ming_cheng=?, di_zhi=?, lian_xi_ren=?, "
            "dian_hua=?, zhuang_tai=? WHERE id=?",
            (ming_cheng, di_zhi, lian_xi_ren, dian_hua, zhuang_tai, id),
        )
        conn.commit()
        return {"ok": True, "msg": "校区已更新"}
    finally:
        conn.close()


@router.get("/shan_chu")
def shan_chu_xing(request: Request, id: int = 0):
    conn = db.get_conn()
    try:
        hang = conn.execute(
            "SELECT zhuang_tai FROM xiaoqu WHERE id = ?", (id,)
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "校区不存在"}
        if hang["zhuang_tai"] != "停用":
            return {"ok": False, "msg": "只有停用的校区才能删除"}
        guo = conn.execute(
            "SELECT COUNT(*) AS n FROM dingdan WHERE xiaoqu_id = ?",
            (id,),
        ).fetchone()
        if guo["n"] > 0:
            return {"ok": False, "msg": "该校区还有 " + str(guo["n"])
                    + " 个订单，不能删除"}
        conn.execute("DELETE FROM xiaoqu WHERE id = ?", (id,))
        conn.commit()
        return {"ok": True, "msg": "校区已删除"}
    finally:
        conn.close()

from app.services import xiaoqu_service

@router.get("/huizong")
def xiaoqu_hui_zong(request: Request):
    # 校区汇总
    conn = db.get_conn()
    try:
        data = xiaoqu_service.xiaoqu_hui_zong(conn)
        return {"ok": True, "data": data}
    finally:
        conn.close()