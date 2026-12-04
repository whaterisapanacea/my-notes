from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye, xiaoqu_ming_ci

router = APIRouter(prefix="/tuifei")


@router.get("/shenqing_list")
def shen_qing_lie_biao(request: Request, dingdan_hao: str = "",
                       xiaoqu_id: int = 0, zhuang_tai: str = "",
                       kaishi: str = "", jieshu: str = "", ye: int = 1,
                       da_xiao: int = 10):
    conn = db.get_conn()
    try:
        neibu = ("SELECT t.*, d.dingdan_hao, d.xueyuan, d.jin_e "
                 "AS dingdan_jin_e FROM tuifei_shenqing t "
                 "LEFT JOIN dingdan d ON t.dingdan_id = d.id")
        tiaojian = " WHERE 1=1"
        canshu = []
        if dingdan_hao:
            tiaojian += " AND d.dingdan_hao LIKE ?"
            canshu.append("%" + dingdan_hao + "%")
        if xiaoqu_id:
            tiaojian += " AND t.xiaoqu_id = ?"
            canshu.append(xiaoqu_id)
        if zhuang_tai:
            tiaojian += " AND t.zhuang_tai = ?"
            canshu.append(zhuang_tai)
        if kaishi:
            tiaojian += " AND t.shen_qing_shijian >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND t.shen_qing_shijian <= ?"
            canshu.append(jieshu)
        rows, zong = fen_ye(conn, neibu, tiaojian, canshu, ye, da_xiao)
        for row in rows:
            row["xiaoqu_ming"] = xiaoqu_ming_ci(conn, row["xiaoqu_id"])
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/add")
def tian_jia_shen_qing(request: Request, dingdan_id: int = 0,
                       xueyuan: str = "", xiaoqu_id: int = 0,
                       tui_fei_jin_e: float = 0, yu_yin: str = "",
                       shen_qing_ren: str = ""):
    conn = db.get_conn()
    try:
        if not dingdan_id:
            return {"ok": False, "msg": "请选择订单"}
        ok, msg = biao_yan_service.jian_cha_tui_fei(
            tui_fei_jin_e, yu_yin)
        if not ok:
            return {"ok": False, "msg": msg}
        hang = conn.execute(
            "SELECT jin_e FROM dingdan WHERE id = ?", (dingdan_id,)
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "订单不存在"}
        if tui_fei_jin_e > hang["jin_e"]:
            return {"ok": False, "msg": "退费金额不能超过订单金额 "
                    + str(hang["jin_e"])}
        guo = conn.execute(
            "SELECT id FROM tuifei_shenqing WHERE dingdan_id = ?",
            (dingdan_id,),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "这个订单已经提交过退费申请了"}
        import datetime
        ri_qi = datetime.date.today().strftime("%Y-%m-%d")
        hao = "TF" + ri_qi.replace("-", "") + \
            str(conn.execute(
                "SELECT COUNT(*) AS n FROM tuifei_shenqing"
            ).fetchone()["n"] + 1).zfill(3)
        cur = conn.execute(
            "INSERT INTO tuifei_shenqing (shen_qing_hao, dingdan_id, "
            "xueyuan, xiaoqu_id, tui_fei_jin_e, yu_yin, "
            "shen_qing_ren, shen_qing_shijian, zhuang_tai) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (hao, dingdan_id, xueyuan, xiaoqu_id, tui_fei_jin_e, yu_yin,
             shen_qing_ren, ri_qi, "待审批"),
        )
        shen_qing_id = cur.lastrowid
        conn.execute(
            "INSERT INTO tuifei_jindu (shen_qing_id, jie_dian, "
            "jie_dian_shijian, zhuang_tai) VALUES (?,?,?,?)",
            (shen_qing_id, "提交申请", ri_qi, "已完成"),
        )
        conn.commit()
        return {"ok": True, "msg": "退费申请已提交：" + hao}
    finally:
        conn.close()


@router.get("/shenpi_list")
def shen_pi_lie_biao(request: Request, shen_qing_id: int = 0,
                     ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if shen_qing_id:
            tiaojian += " AND shen_qing_id = ?"
            canshu.append(shen_qing_id)
        rows, zong = fen_ye(conn, "SELECT * FROM tuifei_shenpi", tiaojian,
                            canshu, ye, da_xiao)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/shenpi")
def shen_pi(request: Request, shen_qing_id: int = 0,
            shen_pi_jie_guo: str = "", yi_jian: str = "",
            shen_pi_ren: str = ""):
    conn = db.get_conn()
    try:
        if not shen_qing_id:
            return {"ok": False, "msg": "缺少申请ID"}
        if shen_pi_jie_guo not in ("批准", "驳回"):
            return {"ok": False, "msg": "审批结果只能选批准或驳回"}
        hang = conn.execute(
            "SELECT zhuang_tai FROM tuifei_shenqing WHERE id = ?",
            (shen_qing_id,),
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "退费申请不存在"}
        if hang["zhuang_tai"] != "待审批":
            return {"ok": False, "msg": "这个申请已经审批过了"}
        import datetime
        ri_qi = datetime.date.today().strftime("%Y-%m-%d")
        conn.execute(
            "UPDATE tuifei_shenqing SET zhuang_tai = ? WHERE id = ?",
            ("已批准" if shen_pi_jie_guo == "批准" else "已驳回",
             shen_qing_id),
        )
        conn.execute(
            "INSERT INTO tuifei_shenpi (shen_qing_id, shen_pi_ren, "
            "shen_pi_jie_guo, yi_jian, shen_pi_shijian) VALUES (?,?,?,?,?)",
            (shen_qing_id, shen_pi_ren, shen_pi_jie_guo, yi_jian, ri_qi),
        )
        jie_dian = "财务审批：" + ("批准" if shen_pi_jie_guo == "批准"
                                  else "驳回")
        if shen_pi_jie_guo == "批准":
            conn.execute(
                "INSERT INTO tuifei_jindu (shen_qing_id, jie_dian, "
                "jie_dian_shijian, zhuang_tai) VALUES (?,?,?,?)",
                (shen_qing_id, jie_dian, ri_qi, "进行中"),
            )
        else:
            conn.execute(
                "INSERT INTO tuifei_jindu (shen_qing_id, jie_dian, "
                "jie_dian_shijian, zhuang_tai) VALUES (?,?,?,?)",
                (shen_qing_id, jie_dian, ri_qi, "已完成"),
            )
        conn.commit()
        return {"ok": True, "msg": "审批已提交"}
    finally:
        conn.close()


@router.get("/jindu_list")
def jindu_lie_biao(request: Request, shen_qing_id: int = 0,
                  zhuang_tai: str = "", ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if shen_qing_id:
            tiaojian += " AND shen_qing_id = ?"
            canshu.append(shen_qing_id)
        if zhuang_tai:
            tiaojian += " AND zhuang_tai = ?"
            canshu.append(zhuang_tai)
        rows, zong = fen_ye(conn, "SELECT * FROM tuifei_jindu", tiaojian,
                            canshu, ye, da_xiao)
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/wancheng")
def biao_ji_shan_chu(request: Request, shen_qing_id: int = 0,
                     jie_dian: str = ""):
    # 财务操作完把进度节点标成已完成，追踪链就闭环了
    conn = db.get_conn()
    try:
        if not shen_qing_id or not jie_dian:
            return {"ok": False, "msg": "缺少申请ID或节点"}
        guo = conn.execute(
            "SELECT id FROM tuifei_jindu WHERE shen_qing_id = ? "
            "AND jie_dian = ?",
            (shen_qing_id, jie_dian),
        ).fetchone()
        if not guo:
            return {"ok": False, "msg": "没有这个进度节点"}
        conn.execute(
            "UPDATE tuifei_jindu SET zhuang_tai = '已完成' WHERE id = ?",
            (guo["id"],),
        )
        conn.commit()
        return {"ok": True, "msg": "节点已更新"}
    finally:
        conn.close()

from app.services import tuifei_service

@router.get("/huizong")
def tui_fei_hui_zong(request: Request, kaishi: str = "", jieshu: str = ""):
    # 退费申请区间汇总
    conn = db.get_conn()
    try:
        data = tuifei_service.tui_fei_hui_zong(conn, kaishi, jieshu)
        if data is None:
            return {"ok": False, "msg": "请先选申请的起止日期"}
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/jindulv")
def tui_fei_jin_du_lv(request: Request, shen_qing_id: int = 0):
    # 退款进度完成率
    conn = db.get_conn()
    try:
        if not shen_qing_id:
            return {"ok": False, "msg": "缺少申请ID"}
        lv = tuifei_service.tui_fei_jindu_wan_cheng_lv(conn, shen_qing_id)
        return {"ok": True, "wan_cheng_lv": lv}
    finally:
        conn.close()

from app.services import tong_ji_service

@router.get("/byxiaoqu")
def tui_fei_by_xiaoqu(request: Request, kaishi: str = "", jieshu: str = ""):
    # 退费按校区统计
    conn = db.get_conn()
    try:
        rows = tong_ji_service.su_tui_fei_by_xiaoqu(conn, kaishi, jieshu)
        if rows is None:
            return {"ok": False, "msg": "请先选统计的起止日期"}
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()