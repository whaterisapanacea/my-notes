from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye

router = APIRouter(prefix="/chae")


@router.get("/list")
def lie_biao(request: Request, dingdan_hao: str = "", kaishi: str = "",
             jieshu: str = "", zhuang_tai: str = "", ye: int = 1,
             da_xiao: int = 10):
    conn = db.get_conn()
    try:
        # 联订单表把订单号带出来，查询和展示都用得上
        tiaojian = " WHERE 1=1"
        canshu = []
        if dingdan_hao:
            tiaojian += " AND d.dingdan_hao LIKE ?"
            canshu.append("%" + dingdan_hao + "%")
        if kaishi:
            tiaojian += " AND c.he_xiao_ri_qi >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND c.he_xiao_ri_qi <= ?"
            canshu.append(jieshu)
        if zhuang_tai:
            tiaojian += " AND c.zhuang_tai = ?"
            canshu.append(zhuang_tai)
        neibu = ("SELECT c.*, d.dingdan_hao, d.xueyuan, d.jin_e AS "
                 "dingdan_jin_e FROM cha_e c LEFT JOIN dingdan d "
                 "ON c.dingdan_id = d.id")
        rows, zong = fen_ye(conn, neibu, tiaojian, canshu, ye, da_xiao)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/paiban")
def pai_cha_e(request: Request, kaishi: str = "", jieshu: str = ""):
    # 实收与课消差额核对：拿订单实收和课消看板数据对比，差额超 5% 记大额
    conn = db.get_conn()
    try:
        if not kaishi or not jieshu:
            return {"ok": False, "msg": "请先选核对的起止日期"}
        dingdan_tiao = conn.execute(
            "SELECT id, dingdan_hao, jin_e FROM dingdan "
            "WHERE xiaDan_shijian >= ? AND xiaDan_shijian <= ? "
            "ORDER BY id",
            (kaishi, jieshu),
        ).fetchall()
        ke_xiao_tiao = conn.execute(
            "SELECT dingdan_id FROM kanban_data "
            "WHERE zhi_biao_lei_xing = 'ke_xiao' "
            "AND zhou_qi >= ? AND zhou_qi <= ?",
            (kaishi, jieshu),
        ).fetchall()
        ke_xiao_ids = set(t["dingdan_id"] for t in ke_xiao_tiao
                          if t["dingdan_id"])
        cha_e_list = []
        for d in dingdan_tiao:
            shi_shou = d["jin_e"]
            ke_xiao = 0
            if d["id"] in ke_xiao_ids:
                row = conn.execute(
                    "SELECT SUM(zhi_zhi) AS s FROM kanban_data "
                    "WHERE zhi_biao_lei_xing = 'ke_xiao' "
                    "AND dingdan_id = ?",
                    (d["id"],),
                ).fetchone()
                ke_xiao = row["s"] or 0
            cha_e = round(shi_shou - ke_xiao, 2)
            # 课消不到实收的 95% 就算差额偏大
            if ke_xiao > 0 and cha_e > shi_shou * 0.05:
                zhuang_tai = "差额偏大"
            elif cha_e == 0:
                zhuang_tai = "一致"
            else:
                zhuang_tai = "正常"
            cha_e_list.append({
                "dingdan_id": d["id"],
                "dingdan_hao": d["dingdan_hao"],
                "shi_shou": shi_shou,
                "ke_xiao": ke_xiao,
                "cha_e": cha_e,
                "zhuang_tai": zhuang_tai,
            })
        return {"ok": True, "lie_biao": cha_e_list}
    finally:
        conn.close()

from app.services import cha_e_service

@router.get("/huizong")
def cha_e_hui_zong(request: Request, kaishi: str = "", jieshu: str = ""):
    # 差额核对区间汇总
    conn = db.get_conn()
    try:
        data = cha_e_service.cha_e_hui_zong(conn, kaishi, jieshu)
        if data is None:
            return {"ok": False, "msg": "请先选核对的起止日期"}
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/save")
def shu_ru_cha_e(request: Request, kaishi: str = "", jieshu: str = "",
                he_xiao_ri_qi: str = ""):
    # 把现算的差额结果落成核对记录
    conn = db.get_conn()
    try:
        if not kaishi or not jieshu:
            return {"ok": False, "msg": "请先选核对的起止日期"}
        if not he_xiao_ri_qi:
            return {"ok": False, "msg": "核对日期不能为空"}
        rows = cha_e_service.ji_suan_cha_e(conn, kaishi, jieshu)
        saved = cha_e_service.shu_ru_cha_e(conn, rows, he_xiao_ri_qi)
        conn.commit()
        return {"ok": True, "msg": "已保存 " + str(saved) + " 条核对记录"}
    finally:
        conn.close()