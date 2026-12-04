from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye

router = APIRouter(prefix="/qudao")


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
        rows, zong = fen_ye(conn, "SELECT * FROM qudao", tiaojian, canshu, ye, da_xiao)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/add")
def tian_jia_qu(request: Request, ming_cheng: str = "", lei_bie: str = "",
                bei_zhu: str = ""):
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_qudao(ming_cheng)
        if not ok:
            return {"ok": False, "msg": msg}
        guo = conn.execute(
            "SELECT id FROM qudao WHERE ming_cheng = ?", (ming_cheng,)
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "渠道名称已存在"}
        cur = conn.execute(
            "INSERT INTO qudao (ming_cheng, lei_bie, bei_zhu) "
            "VALUES (?,?,?)",
            (ming_cheng, lei_bie, bei_zhu),
        )
        conn.commit()
        return {"ok": True, "msg": "渠道已添加", "id": cur.lastrowid}
    finally:
        conn.close()


@router.get("/update")
def geng_gai_qu(request: Request, id: int = 0, ming_cheng: str = "",
                lei_bie: str = "", bei_zhu: str = ""):
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_qudao(ming_cheng)
        if not ok:
            return {"ok": False, "msg": msg}
        guo = conn.execute(
            "SELECT id FROM qudao WHERE ming_cheng = ? AND id != ?",
            (ming_cheng, id),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "渠道名称已被别的渠道占用"}
        conn.execute(
            "UPDATE qudao SET ming_cheng=?, lei_bie=?, bei_zhu=? "
            "WHERE id=?",
            (ming_cheng, lei_bie, bei_zhu, id),
        )
        conn.commit()
        return {"ok": True, "msg": "渠道已更新"}
    finally:
        conn.close()


@router.get("/shan_chu")
def shan_chu_qu(request: Request, id: int = 0):
    conn = db.get_conn()
    try:
        hang = conn.execute(
            "SELECT ming_cheng FROM qudao WHERE id = ?", (id,)
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "渠道不存在"}
        guo = conn.execute(
            "SELECT COUNT(*) AS n FROM dingdan WHERE qudao_id = ?",
            (id,),
        ).fetchone()
        if guo["n"] > 0:
            return {"ok": False, "msg": "该渠道还有 " + str(guo["n"])
                    + " 个订单，不能删除"}
        conn.execute("DELETE FROM qudao WHERE id = ?", (id,))
        conn.commit()
        return {"ok": True, "msg": "渠道已删除"}
    finally:
        conn.close()

from app.services import qudao_service

@router.get("/huizong")
def qudao_hui_zong(request: Request):
    # 渠道汇总
    conn = db.get_conn()
    try:
        data = qudao_service.qudao_hui_zong(conn)
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/zhuanhua")
def qudao_zhuan_hua_lv(request: Request, qudao_id: int = 0,
                       kaishi: str = "", jieshu: str = ""):
    # 渠道转化率：成交数 / 到访数
    conn = db.get_conn()
    try:
        if not qudao_id:
            return {"ok": False, "msg": "缺少渠道ID"}
        lv = qudao_service.qudao_zhuan_hua_lv(conn, qudao_id, kaishi, jieshu)
        return {"ok": True, "zhuan_hua_lv": lv}
    finally:
        conn.close()


@router.get("/paiming")
def qudao_pai_ming(request: Request, kaishi: str = "", jieshu: str = ""):
    # 渠道按订单数排名
    conn = db.get_conn()
    try:
        rows = qudao_service.qudao_pai_ming_by_dingdan(conn, kaishi, jieshu)
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()