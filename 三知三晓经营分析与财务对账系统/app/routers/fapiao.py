from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye, dingdan_hui_ying

router = APIRouter(prefix="/fapiao")


@router.get("/list")
def lie_biao(request: Request, fapiao_hao: str = "", dingdan_hao: str = "",
             zhuang_tai: str = "", kaishi: str = "", jieshu: str = "",
             ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        neibu = ("SELECT f.*, d.dingdan_hao, d.xueyuan, d.jin_e "
                 "AS dingdan_jin_e FROM fapiao f "
                 "LEFT JOIN dingdan d ON f.dingdan_id = d.id")
        tiaojian = " WHERE 1=1"
        canshu = []
        if fapiao_hao:
            tiaojian += " AND f.fapiao_hao LIKE ?"
            canshu.append("%" + fapiao_hao + "%")
        if dingdan_hao:
            tiaojian += " AND d.dingdan_hao LIKE ?"
            canshu.append("%" + dingdan_hao + "%")
        if zhuang_tai:
            tiaojian += " AND f.zhuang_tai = ?"
            canshu.append(zhuang_tai)
        if kaishi:
            tiaojian += " AND f.kai_piao_shijian >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND f.kai_piao_shijian <= ?"
            canshu.append(jieshu)
        rows, zong = fen_ye(conn, neibu, tiaojian, canshu, ye, da_xiao)
        for row in rows:
            row["shui_lv_display"] = "{:.0%}".format(row["shui_lv"] or 0)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/add")
def kai_fa_piao(request: Request, dingdan_id: int = 0,
                kai_piao_jin_e: float = 0, shui_lv: float = 0.06):
    conn = db.get_conn()
    try:
        if not dingdan_id:
            return {"ok": False, "msg": "请选择订单"}
        ok, msg = biao_yan_service.jian_cha_fa_piao(
            kai_piao_jin_e, shui_lv)
        if not ok:
            return {"ok": False, "msg": msg}
        from app.dao import dingdan_dao
        jin_e = dingdan_dao.dao_dingdan_jin_e_by_id(conn, dingdan_id)
        if not jin_e:
            return {"ok": False, "msg": "订单不存在"}
        if kai_piao_jin_e > hang["jin_e"]:
            return {"ok": False, "msg": "开票金额不能超过订单金额 "
                    + str(hang["jin_e"])}
        guo = conn.execute(
            "SELECT id FROM fapiao WHERE dingdan_id = ?",
            (dingdan_id,),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "这个订单已经开过票了"}
        import datetime
        ri_qi = datetime.date.today().strftime("%Y-%m-%d")
        hao = "FP" + ri_qi.replace("-", "") + \
            str(conn.execute(
                "SELECT COUNT(*) AS n FROM fapiao"
            ).fetchone()["n"] + 1).zfill(3)
        shui_e = round(kai_piao_jin_e * shui_lv, 2)
        cur = conn.execute(
            "INSERT INTO fapiao (fapiao_hao, dingdan_id, kai_piao_jin_e, "
            "shui_lv, shui_e, kai_piao_shijian, zhuang_tai) "
            "VALUES (?,?,?,?,?,?,?)",
            (hao, dingdan_id, kai_piao_jin_e, shui_lv, shui_e,
             ri_qi, "已开票"),
        )
        conn.commit()
        return {"ok": True, "msg": "发票已开具：" + hao,
                "id": cur.lastrowid}
    finally:
        conn.close()


@router.get("/shan_chu")
def shan_chu_fa_piao(request: Request, id: int = 0):
    conn = db.get_conn()
    try:
        hang = conn.execute(
            "SELECT zhuang_tai FROM fapiao WHERE id = ?", (id,)
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "发票不存在"}
        if hang["zhuang_tai"] != "未开票":
            return {"ok": False, "msg": "已开票的发票不能删除"}
        conn.execute("DELETE FROM fapiao WHERE id = ?", (id,))
        conn.commit()
        return {"ok": True, "msg": "发票已删除"}
    finally:
        conn.close()

from app.services import fapiao_service

@router.get("/huizong")
def fa_piao_hui_zong(request: Request, kaishi: str = "", jieshu: str = ""):
    # 开票区间汇总
    conn = db.get_conn()
    try:
        data = fapiao_service.fa_piao_shu_ji_tong_ji(conn, kaishi, jieshu)
        if data is None:
            return {"ok": False, "msg": "请先选开票的起止日期"}
        return {"ok": True, "data": data}
    finally:
        conn.close()