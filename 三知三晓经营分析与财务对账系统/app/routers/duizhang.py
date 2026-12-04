from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye, xiaoqu_ming_ci

router = APIRouter(prefix="/duizhang")


@router.get("/list")
def lie_biao(request: Request, duizhang_ri_qi: str = "", xiaoqu_id: int = 0,
             zhuang_tai: str = "", ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if duizhang_ri_qi:
            tiaojian += " AND duizhang_ri_qi = ?"
            canshu.append(duizhang_ri_qi)
        if xiaoqu_id:
            tiaojian += " AND xiaoqu_id = ?"
            canshu.append(xiaoqu_id)
        if zhuang_tai:
            tiaojian += " AND zhuang_tai = ?"
            canshu.append(zhuang_tai)
        rows, zong = fen_ye(conn, "SELECT * FROM duizhang", tiaojian, canshu, ye, da_xiao)
        for row in rows:
            row["xiaoqu_ming"] = xiaoqu_ming_ci(conn, row["xiaoqu_id"])
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/changduankuan_list")
def chang_duan_kuan_lie_biao(request: Request, duizhang_id: int = 0,
                             lei_xing: str = "", ye: int = 1,
                             da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if duizhang_id:
            tiaojian += " AND duizhang_id = ?"
            canshu.append(duizhang_id)
        if lei_xing:
            tiaojian += " AND lei_xing = ?"
            canshu.append(lei_xing)
        from app.dao import duizhang_dao
        rows = duizhang_dao.cha_xun_chang_duan_kuan_by_duizhang(
            conn, duizhang_id)
        zong = len(rows)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/oudan_list")
def lou_dan_lie_biao(request: Request, duizhang_id: int = 0,
                     ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if duizhang_id:
            tiaojian += " AND duizhang_id = ?"
            canshu.append(duizhang_id)
        from app.dao import duizhang_dao
        rows = duizhang_dao.cha_xun_lou_dan_by_duizhang(
            conn, duizhang_id)
        zong = len(rows)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/paiban")
def pai_dui_zhang(request: Request, kaishi: str = "", jieshu: str = "",
                  xiaoqu_id: int = 0):
    # 自动对账：把订单流水和支付流水按订单号配对，算出长短款和漏单
    conn = db.get_conn()
    try:
        if not kaishi or not jieshu:
            return {"ok": False, "msg": "请先选对账的起止日期"}
        dingdan_tiao = conn.execute(
            "SELECT id, dingdan_hao, jin_e FROM dingdan "
            "WHERE xiaDan_shijian >= ? AND xiaDan_shijian <= ? "
            "ORDER BY id",
            (kaishi, jieshu),
        ).fetchall()
        zhifu_tiao = conn.execute(
            "SELECT id, dingdan_id, jin_e FROM zhifu_liushui "
            "WHERE zhifu_shijian >= ? AND zhifu_shijian <= ? "
            "AND zhuang_tai = '成功' ORDER BY id",
            (kaishi, jieshu),
        ).fetchall()
        # 订单号 -> 支付金额，一笔订单可能多笔支付，金额先累加
        zhifu_map = {}
        for t in zhifu_tiao:
            dingdan_id = t["dingdan_id"]
            if dingdan_id not in zhifu_map:
                zhifu_map[dingdan_id] = 0
            zhifu_map[dingdan_id] += t["jin_e"]
        chang_kuan = []
        duan_kuan = []
        lou_dan = []
        he_zhang = 0
        for d in dingdan_tiao:
            dingdan_id = d["id"]
            shiying = zhifu_map.get(dingdan_id, 0)
            cha_e = round(d["jin_e"] - shiying, 2)
            if cha_e == 0:
                he_zhang += 1
                continue
            if cha_e > 0:
                # 实收少于订单金额，短款
                duan_kuan.append({
                    "lei_xing": "短款",
                    "jin_e": cha_e,
                    "dingdan_id": dingdan_id,
                    "shuo_ming": "订单 " + d["dingdan_hao"]
                                + " 金额 " + str(d["jin_e"])
                                + "，实收 " + str(round(shiying, 2)),
                })
            else:
                # 实收多于订单金额，长款
                chang_kuan.append({
                    "lei_xing": "长款",
                    "jin_e": -cha_e,
                    "dingdan_id": dingdan_id,
                    "shuo_ming": "订单 " + d["dingdan_hao"]
                                + " 金额 " + str(d["jin_e"])
                                + "，实收 " + str(round(shiying, 2)),
                })
        # 有支付但订单里找不到的，算漏单（订单缺失）
        order_ids = set(d["id"] for d in dingdan_tiao)
        for t in zhifu_tiao:
            if t["dingdan_id"] not in order_ids and t["dingdan_id"] != 0:
                lou_dan.append({
                    "dingdan_id": t["dingdan_id"],
                    "jin_e": t["jin_e"],
                    "shuo_ming": "流水 " + str(t["id"])
                                + " 对应的订单在对账范围内找不到",
                })
        return {
            "ok": True,
            "he_zhang": he_zhang,
            "chang_kuan": chang_kuan,
            "duan_kuan": duan_kuan,
            "lou_dan": lou_dan,
        }
    finally:
        conn.close()


@router.get("/save")
def shu_ru_dui_zhang(request: Request, duizhang_ri_qi: str = "",
                    kaishi: str = "", jieshu: str = "",
                    xiaoqu_id: int = 0):
    # 把自动对账结果落成一张对账单和明细，方便后续追踪
    conn = db.get_conn()
    try:
        if not duizhang_ri_qi:
            return {"ok": False, "msg": "对账日期不能为空"}
        guo = conn.execute(
            "SELECT id FROM duizhang WHERE duizhang_ri_qi = ?",
            (duizhang_ri_qi,),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "这个日期已经对过账了"}
        result = pai_dui_zhang(request, kaishi, jieshu, xiaoqu_id)
        if not result.get("ok"):
            return result
        chang_kuan_hui = round(
            sum(c["jin_e"] for c in result["chang_kuan"]), 2)
        duan_kuan_hui = round(
            sum(c["jin_e"] for c in result["duan_kuan"]), 2)
        suoyou = conn.execute(
            "SELECT COUNT(*) AS n FROM duizhang"
        ).fetchone()["n"]
        hao = "DZ" + duizhang_ri_qi.replace("-", "") + \
            str(suoyou + 1).zfill(3)
        cur = conn.execute(
            "INSERT INTO duizhang (duizhang_hao, duizhang_ri_qi, "
            "zhuang_tai, chang_kuan_hui_jia, duan_kuan_hui_jia, "
            "lou_dan_shu) VALUES (?,?,?,?,?,?)",
            (hao, duizhang_ri_qi, "待处理", chang_kuan_hui, duan_kuan_hui,
             len(result["lou_dan"])),
        )
        duizhang_id = cur.lastrowid
        for c in result["chang_kuan"] + result["duan_kuan"]:
            conn.execute(
                "INSERT INTO chang_duan_kuan (duizhang_id, lei_xing, "
                "jin_e, dingdan_id, shuo_ming) VALUES (?,?,?,?,?)",
                (duizhang_id, c["lei_xing"], c["jin_e"], c["dingdan_id"],
                 c["shuo_ming"]),
            )
        for l in result["lou_dan"]:
            conn.execute(
                "INSERT INTO lou_dan (duizhang_id, dingdan_id, jin_e, "
                "shuo_ming) VALUES (?,?,?,?)",
                (duizhang_id, l["dingdan_id"], l["jin_e"], l["shuo_ming"]),
            )
        conn.commit()
        return {"ok": True, "msg": "对账单已生成：" + hao,
                "duizhang_id": duizhang_id}
    finally:
        conn.close()

from app.services import duizhang_service

@router.get("/huizong")
def duizhang_hui_zong(request: Request, kaishi: str = "", jieshu: str = ""):
    # 对账区间汇总：平账数、长短款笔数、漏单数
    conn = db.get_conn()
    try:
        data = duizhang_service.duizhang_hui_zong(conn, kaishi, jieshu)
        if data is None:
            return {"ok": False, "msg": "请先选对账的起止日期"}
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/wancheng")
def biao_ji_duizhang(request: Request, id: int = 0):
    # 财务处理完把对账单标成已处理
    conn = db.get_conn()
    try:
        ok, msg = duizhang_service.biao_ji_yi_chu_li(conn, id)
        conn.commit()
        return {"ok": ok, "msg": msg}
    finally:
        conn.close()

from app.services import tong_ji_service

@router.get("/byxiaoqu")
def duizhang_by_xiaoqu(request: Request, kaishi: str = "", jieshu: str = ""):
    # 对账按校区统计
    conn = db.get_conn()
    try:
        rows = tong_ji_service.su_duizhang_by_xiaoqu(conn, kaishi, jieshu)
        if rows is None:
            return {"ok": False, "msg": "请先选统计的起止日期"}
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()