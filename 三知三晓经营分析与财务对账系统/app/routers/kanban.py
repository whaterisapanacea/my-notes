from fastapi import APIRouter, Request

from app import db
from app.common import fen_ye, xiaoqu_ming_ci, kecheng_ming_ci, qudao_ming_ci

router = APIRouter(prefix="/kanban")

# 六类指标的显示名，前端下拉和列头都用这份
ZHI_BIAO_MING_MING = {
    "ying_shou": "营收",
    "ke_xiao": "课消",
    "dao_fang": "到访",
    "zhuan_hua": "转化",
    "xu_fei": "续费",
    "tui_fei": "退费",
}


@router.get("/zhibiao")
def zhi_biao_lie_biao():
    return [{"bian_hao": k, "ming_cheng": v}
            for k, v in ZHI_BIAO_MING_MING.items()]


@router.get("/list")
def lie_biao(request: Request, zhi_biao_lei_xing: str = "",
             kaishi: str = "", jieshu: str = "", xiaoqu_id: int = 0,
             kecheng_id: int = 0, qudao_id: int = 0, ye: int = 1,
             da_xiao: int = 10):
    if zhi_biao_lei_xing not in ZHI_BIAO_MING_MING:
        return {"ok": False, "msg": "指标类型不对，"
                "可选：" + "/".join(ZHI_BIAO_MING_MING.keys())}
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if zhi_biao_lei_xing:
            tiaojian += " AND zhi_biao_lei_xing = ?"
            canshu.append(zhi_biao_lei_xing)
        if kaishi:
            tiaojian += " AND zhou_qi >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND zhou_qi <= ?"
            canshu.append(jieshu)
        if xiaoqu_id:
            tiaojian += " AND xiaoqu_id = ?"
            canshu.append(xiaoqu_id)
        if kecheng_id:
            tiaojian += " AND kecheng_id = ?"
            canshu.append(kecheng_id)
        if qudao_id:
            tiaojian += " AND qudao_id = ?"
            canshu.append(qudao_id)
        rows, zong = fen_ye(conn, "SELECT * FROM kanban_data", tiaojian,
                            canshu, ye, da_xiao,
                            order_by="zhou_qi DESC, zhi_zhi DESC")
        for row in rows:
            row["xiaoqu_ming"] = xiaoqu_ming_ci(conn, row["xiaoqu_id"])
            row["kecheng_ming"] = kecheng_ming_ci(conn, row["kecheng_id"])
            row["qudao_ming"] = qudao_ming_ci(conn, row["qudao_id"])
        return {
            "lie_biao": rows,
            "zong": zong,
            "ye": ye,
            "da_xiao": da_xiao,
            "zhi_biao_ming": ZHI_BIAO_MING_MING.get(zhi_biao_lei_xing, ""),
        }
    finally:
        conn.close()


@router.get("/huizong")
def huizong(request: Request, zhi_biao_lei_xing: str = "",
            kaishi: str = "", jieshu: str = "", xiaoqu_id: int = 0,
            kecheng_id: int = 0, qudao_id: int = 0):
    # 不分页的总汇总，看板首页大数字用
    if zhi_biao_lei_xing not in ZHI_BIAO_MING_MING:
        return {"ok": False, "msg": "指标类型不对"}
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if zhi_biao_lei_xing:
            tiaojian += " AND zhi_biao_lei_xing = ?"
            canshu.append(zhi_biao_lei_xing)
        if kaishi:
            tiaojian += " AND zhou_qi >= ?"
            canshu.append(kaishi)
        if jieshu:
            tiaojian += " AND zhou_qi <= ?"
            canshu.append(jieshu)
        if xiaoqu_id:
            tiaojian += " AND xiaoqu_id = ?"
            canshu.append(xiaoqu_id)
        if kecheng_id:
            tiaojian += " AND kecheng_id = ?"
            canshu.append(kecheng_id)
        if qudao_id:
            tiaojian += " AND qudao_id = ?"
            canshu.append(qudao_id)
        row = conn.execute(
            "SELECT COALESCE(SUM(zhi_zhi),0) AS zhi_zhi_sum, "
            "COALESCE(SUM(shu_liang),0) AS shu_liang_sum, "
            "COUNT(*) AS tiao_shu "
            "FROM (SELECT * FROM kanban_data" + tiaojian + ")",
            canshu,
        ).fetchone()
        by_xiaoqu = [dict(r) for r in conn.execute(
            "SELECT xiaoqu_id, SUM(zhi_zhi) AS zhi_zhi, "
            "SUM(shu_liang) AS shu_liang "
            "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
            "GROUP BY xiaoqu_id ORDER BY zhi_zhi DESC",
            canshu,
        ).fetchall()]
        for r in by_xiaoqu:
            r["xiaoqu_ming"] = xiaoqu_ming_ci(conn, r["xiaoqu_id"])
        by_qudao = [dict(r) for r in conn.execute(
            "SELECT qudao_id, SUM(zhi_zhi) AS zhi_zhi, "
            "SUM(shu_liang) AS shu_liang "
            "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
            "GROUP BY qudao_id ORDER BY zhi_zhi DESC",
            canshu,
        ).fetchall()]
        for r in by_qudao:
            r["qudao_ming"] = qudao_ming_ci(conn, r["qudao_id"])
        by_kecheng = [dict(r) for r in conn.execute(
            "SELECT kecheng_id, SUM(zhi_zhi) AS zhi_zhi, "
            "SUM(shu_liang) AS shu_liang "
            "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
            "GROUP BY kecheng_id ORDER BY zhi_zhi DESC",
            canshu,
        ).fetchall()]
        for r in by_kecheng:
            r["kecheng_ming"] = kecheng_ming_ci(conn, r["kecheng_id"])
        return {
            "zhi_zhi_sum": row["zhi_zhi_sum"],
            "shu_liang_sum": row["shu_liang_sum"],
            "tiao_shu": row["tiao_shu"],
            "by_xiaoqu": by_xiaoqu,
            "by_qudao": by_qudao,
            "by_kecheng": by_kecheng,
        }
    finally:
        conn.close()

from app.services import kanban_service


@router.get("/yuebao")
def yue_bao_hui_zong(request: Request, zhi_biao_lei_xing: str = "",
                    kaishi: str = "", jieshu: str = "",
                    xiaoqu_id: int = 0, kecheng_id: int = 0,
                    qudao_id: int = 0):
    # 月度汇总：指标按月归堆，月报用
    conn = db.get_conn()
    try:
        rows = kanban_service.su_yue_kanban(
            conn, zhi_biao_lei_xing, kaishi, jieshu,
            xiaoqu_id, kecheng_id, qudao_id)
        if rows is None:
            return {"ok": False, "msg": "指标类型不对"}
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()


@router.get("/zhoubao")
def zhou_bao_hui_zong(request: Request, zhi_biao_lei_xing: str = "",
                      kaishi: str = "", jieshu: str = "",
                      xiaoqu_id: int = 0):
    # 周汇总：指标按周归堆，周报趋势用
    conn = db.get_conn()
    try:
        rows = kanban_service.su_zhou_kanban(
            conn, zhi_biao_lei_xing, kaishi, jieshu, xiaoqu_id)
        if rows is None:
            return {"ok": False, "msg": "指标类型不对"}
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()


@router.get("/xiaoqupaiming")
def xiao_qu_pai_ming(request: Request, zhi_biao_lei_xing: str = "",
                     kaishi: str = "", jieshu: str = ""):
    # 校区排名
    conn = db.get_conn()
    try:
        rows = kanban_service.su_xiaoqu_pai_ming(
            conn, zhi_biao_lei_xing, kaishi, jieshu)
        if rows is None:
            return {"ok": False, "msg": "指标类型不对"}
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()


@router.get("/kechengpaiming")
def ke_cheng_pai_ming(request: Request, zhi_biao_lei_xing: str = "",
                      kaishi: str = "", jieshu: str = ""):
    # 课程排名
    conn = db.get_conn()
    try:
        rows = kanban_service.su_kecheng_pai_ming(
            conn, zhi_biao_lei_xing, kaishi, jieshu)
        if rows is None:
            return {"ok": False, "msg": "指标类型不对"}
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()


@router.get("/qudaopaiming")
def qu_dao_pai_ming(request: Request, zhi_biao_lei_xing: str = "",
                    kaishi: str = "", jieshu: str = ""):
    # 渠道排名
    conn = db.get_conn()
    try:
        rows = kanban_service.su_qudao_pai_ming(
            conn, zhi_biao_lei_xing, kaishi, jieshu)
        if rows is None:
            return {"ok": False, "msg": "指标类型不对"}
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()

from app.services import tong_ji_service

@router.get("/huanbi")
def kanban_huan_bi(request: Request, zhi_biao_lei_xing: str = "",
                   kaishi: str = "", jieshu: str = "",
                   xiaoqu_id: int = 0):
    # 环比：本期与上期对比
    conn = db.get_conn()
    try:
        data = tong_ji_service.su_huan_bi(
            conn, zhi_biao_lei_xing, kaishi, jieshu, xiaoqu_id)
        if data is None:
            return {"ok": False, "msg": "指标类型不对或区间不完整"}
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/qudaozhuanhua")
def qudao_zhuan_hua_tong_ji(request: Request, kaishi: str = "",
                            jieshu: str = ""):
    # 渠道转化统计
    conn = db.get_conn()
    try:
        rows = tong_ji_service.su_qudao_zhuan_hua_tong_ji(
            conn, kaishi, jieshu)
        if rows is None:
            return {"ok": False, "msg": "请先选统计的起止日期"}
        return {"ok": True, "lie_biao": rows}
    finally:
        conn.close()


@router.get("/xueyuandaofang")
def xue_yuan_dao_fang_tong_ji(request: Request, kaishi: str = "",
                              jieshu: str = ""):
    # 到访与学员总体转化
    conn = db.get_conn()
    try:
        data = tong_ji_service.su_xueyuan_dao_fang_tong_ji(
            conn, kaishi, jieshu)
        if data is None:
            return {"ok": False, "msg": "请先选统计的起止日期"}
        return {"ok": True, "data": data}
    finally:
        conn.close()