from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye

router = APIRouter(prefix="/yujing")


@router.get("/list")
def lie_biao(request: Request, zhi_biao: str = "", yujing_deng_ji: str = "",
             kaishi: str = "", jieshu: str = "", ye: int = 1,
             da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if zhi_biao:
            tiaojian += " AND zhi_biao LIKE ?"
            canshu.append("%" + zhi_biao + "%")
        if yujing_deng_ji:
            tiaojian += " AND yujing_deng_ji = ?"
            canshu.append(yujing_deng_ji)
        if kaishi:
            tiaojian += " AND fa_xian_shijian >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND fa_xian_shijian <= ?"
            canshu.append(jieshu)
        rows, zong = fen_ye(conn, "SELECT * FROM yujing", tiaojian, canshu, ye, da_xiao)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/paiban")
def pai_yu_jing(request: Request, kaishi: str = "", jieshu: str = "",
                xiaoqu_id: int = 0):
    # 扫一遍看板数据：转化率低于 8%、退费金额超 500、有长短款就出预警
    conn = db.get_conn()
    try:
        if not kaishi or not jieshu:
            return {"ok": False, "msg": "请先选预警的起止日期"}
        yu_jing_list = []
        # 转化率预警
        zhuan_hua = conn.execute(
            "SELECT zhou_qi, xiaoqu_id, zhi_zhi FROM kanban_data "
            "WHERE zhi_biao_lei_xing = 'zhuan_hua' "
            "AND zhou_qi >= ? AND zhou_qi <= ?",
            (kaishi, jieshu),
        ).fetchall()
        for t in zhuan_hua:
            if t["zhi_zhi"] is not None and t["zhi_zhi"] < 8.0:
                yu_jing_list.append({
                    "zhi_biao": "转化率",
                    "yujing_deng_ji": "低",
                    "shi_ji_zhi": t["zhi_zhi"],
                    "yu_zhi": 8.0,
                    "shuo_ming": t["zhou_qi"] + " 转化率只有 "
                                + str(t["zhi_zhi"]) + "%，低于 8%",
                })
        # 退费金额预警
        tui_fei = conn.execute(
            "SELECT zhou_qi, xiaoqu_id, zhi_zhi FROM kanban_data "
            "WHERE zhi_biao_lei_xing = 'tui_fei' "
            "AND zhou_qi >= ? AND zhou_qi <= ?",
            (kaishi, jieshu),
        ).fetchall()
        for t in tui_fei:
            if t["zhi_zhi"] and t["zhi_zhi"] > 500:
                yu_jing_list.append({
                    "zhi_biao": "退费金额",
                    "yujing_deng_ji": "高",
                    "shi_ji_zhi": t["zhi_zhi"],
                    "yu_zhi": 500,
                    "shuo_ming": t["zhou_qi"] + " 退费 "
                                + str(t["zhi_zhi"]) + " 元，超过 500 元",
                })
        # 长短款预警
        dz = conn.execute(
            "SELECT duizhang_ri_qi, chang_kuan_hui_jia, "
            "duan_kuan_hui_jia FROM duizhang "
            "WHERE duizhang_ri_qi >= ? AND duizhang_ri_qi <= ?",
            (kaishi, jieshu),
        ).fetchall()
        for t in dz:
            if t["chang_kuan_hui_jia"] > 0 or t["duan_kuan_hui_jia"] > 0:
                yu_jing_list.append({
                    "zhi_biao": "长短款",
                    "yujing_deng_ji": "高",
                    "shi_ji_zhi": t["chang_kuan_hui_jia"]
                                 + t["duan_kuan_hui_jia"],
                    "yu_zhi": 0,
                    "shuo_ming": t["duizhang_ri_qi"] + " 有对账单存在"
                                "长短款",
                })
        return {"ok": True, "yu_jing_list": yu_jing_list}
    finally:
        conn.close()


@router.get("/save")
def shu_ru_yu_jing(request: Request, zhi_biao: str = "",
                  yujing_deng_ji: str = "", shi_ji_zhi: float = 0,
                  yu_zhi: float = 0, shuo_ming: str = ""):
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_yu_jing(
            zhi_biao, yujing_deng_ji)
        if not ok:
            return {"ok": False, "msg": msg}
        import datetime
        ri_qi = datetime.date.today().strftime("%Y-%m-%d")
        hao = "YJ" + ri_qi.replace("-", "") + \
            str(conn.execute(
                "SELECT COUNT(*) AS n FROM yujing"
            ).fetchone()["n"] + 1).zfill(3)
        conn.execute(
            "INSERT INTO yujing (yujing_hao, zhi_biao, yujing_deng_ji, "
            "shi_ji_zhi, yu_zhi, fa_xian_shijian, zhuang_tai) "
            "VALUES (?,?,?,?,?,?,?)",
            (hao, zhi_biao, yujing_deng_ji, shi_ji_zhi, yu_zhi,
             ri_qi, "未处理"),
        )
        conn.commit()
        return {"ok": True, "msg": "预警已记录：" + hao}
    finally:
        conn.close()


@router.get("/mark")
def biao_ji_yi_chu_li(request: Request, id: int = 0):
    conn = db.get_conn()
    try:
        hang = conn.execute(
            "SELECT id FROM yujing WHERE id = ?", (id,)
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "预警不存在"}
        conn.execute(
            "UPDATE yujing SET zhuang_tai = '已处理' WHERE id = ?",
            (id,),
        )
        conn.commit()
        return {"ok": True, "msg": "预警已标记为已处理"}
    finally:
        conn.close()

from app.services import yujing_service

@router.get("/huizong")
def yu_jing_hui_zong(request: Request, kaishi: str = "", jieshu: str = ""):
    # 预警区间汇总
    conn = db.get_conn()
    try:
        data = yujing_service.yu_jing_hui_zong(conn, kaishi, jieshu)
        if data is None:
            return {"ok": False, "msg": "请先选预警的起止日期"}
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/save")
def shu_ru_yu_jing(request: Request, kaishi: str = "", jieshu: str = ""):
    # 把扫描出的预警落库
    conn = db.get_conn()
    try:
        if not kaishi or not jieshu:
            return {"ok": False, "msg": "请先选扫描的起止日期"}
        rows = yujing_service.paiban_yu_jing(conn, kaishi, jieshu)
        import datetime
        ri_qi = datetime.date.today().strftime("%Y-%m-%d")
        saved = yujing_service.shu_ru_yu_jing(conn, rows, ri_qi)
        conn.commit()
        return {"ok": True, "msg": "已保存 " + str(saved) + " 条预警"}
    finally:
        conn.close()