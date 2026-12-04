from fastapi import APIRouter, Request

from app import db
from app.services import biao_yan_service
from app.common import fen_ye, xiaoqu_ming_ci

router = APIRouter(prefix="/ribao")


@router.get("/list")
def lie_biao(request: Request, ribao_ri_qi: str = "", xiaoqu_id: int = 0,
             zhuang_tai: str = "", ye: int = 1, da_xiao: int = 10):
    conn = db.get_conn()
    try:
        tiaojian = " WHERE 1=1"
        canshu = []
        if ribao_ri_qi:
            tiaojian += " AND ribao_ri_qi = ?"
            canshu.append(ribao_ri_qi)
        if xiaoqu_id:
            tiaojian += " AND xiaoqu_id = ?"
            canshu.append(xiaoqu_id)
        if zhuang_tai:
            tiaojian += " AND zhuang_tai = ?"
            canshu.append(zhuang_tai)
        rows, zong = fen_ye(conn, "SELECT * FROM ribao", tiaojian, canshu, ye, da_xiao)
        for row in rows:
            row["xiaoqu_ming"] = xiaoqu_ming_ci(conn, row["xiaoqu_id"])
        return {"lie_biao": rows, "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/shengcheng")
def sheng_cheng_ri_bao(request: Request, ribao_ri_qi: str = "",
                      xiaoqu_id: int = 0):
    # 按看板数据生成日报：营收、课消、预警数都从 kanban_data 现算
    conn = db.get_conn()
    try:
        ok, msg = biao_yan_service.jian_cha_ri_bao(ribao_ri_qi)
        if not ok:
            return {"ok": False, "msg": msg}
        ying_shou = conn.execute(
            "SELECT COALESCE(SUM(zhi_zhi),0) AS s FROM kanban_data "
            "WHERE zhi_biao_lei_xing = 'ying_shou' "
            "AND zhou_qi = ? AND xiaoqu_id = ?",
            (ribao_ri_qi, xiaoqu_id),
        ).fetchone()["s"]
        ke_xiao = conn.execute(
            "SELECT COALESCE(SUM(zhi_zhi),0) AS s FROM kanban_data "
            "WHERE zhi_biao_lei_xing = 'ke_xiao' "
            "AND zhou_qi = ? AND xiaoqu_id = ?",
            (ribao_ri_qi, xiaoqu_id),
        ).fetchone()["s"]
        yu_jing_shu = conn.execute(
            "SELECT COUNT(*) AS n FROM yujing "
            "WHERE fa_xian_shijian = ?",
            (ribao_ri_qi,),
        ).fetchone()["n"]
        guo = conn.execute(
            "SELECT id FROM ribao WHERE ribao_ri_qi = ? "
            "AND xiaoqu_id = ?",
            (ribao_ri_qi, xiaoqu_id),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "这个校区这个日期已经生成过日报了"}
        import datetime
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        cur = conn.execute(
            "INSERT INTO ribao (ribao_ri_qi, xiaoqu_id, ying_shou, "
            "ke_xiao, yu_jing_shu, tui_song_shijian, zhuang_tai) "
            "VALUES (?,?,?,?,?,?,?)",
            (ribao_ri_qi, xiaoqu_id, ying_shou, ke_xiao, yu_jing_shu,
             now, "已推送"),
        )
        conn.commit()
        return {
            "ok": True,
            "msg": "日报已生成",
            "id": cur.lastrowid,
            "ying_shou": ying_shou,
            "ke_xiao": ke_xiao,
            "yu_jing_shu": yu_jing_shu,
        }
    finally:
        conn.close()


@router.get("/peizhi_list")
def pei_zhi_lie_biao(request: Request):
    conn = db.get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM tui_song_peizhi ORDER BY id"
        ).fetchall()
        return {"lie_biao": list(rows)}
    finally:
        conn.close()


@router.get("/peizhi_add")
def pei_zhi_add(request: Request, tui_song_shijian: str = "",
                jie_shou_ren: str = "", qiyong: int = 1):
    conn = db.get_conn()
    try:
        if not tui_song_shijian.strip():
            return {"ok": False, "msg": "推送时间不能为空"}
        if not jie_shou_ren.strip():
            return {"ok": False, "msg": "接收人不能为空"}
        guo = conn.execute(
            "SELECT id FROM tui_song_peizhi WHERE tui_song_shijian = ?",
            (tui_song_shijian,),
        ).fetchone()
        if guo:
            return {"ok": False, "msg": "这个推送时间已经配置过了"}
        cur = conn.execute(
            "INSERT INTO tui_song_peizhi "
            "(tui_song_shijian, jie_shou_ren, qiyong) VALUES (?,?,?)",
            (tui_song_shijian, jie_shou_ren, 1 if qiyong else 0),
        )
        conn.commit()
        return {"ok": True, "msg": "推送配置已添加", "id": cur.lastrowid}
    finally:
        conn.close()


@router.get("/peizhi_update")
def pei_zhi_update(request: Request, id: int = 0,
                  tui_song_shijian: str = "", jie_shou_ren: str = "",
                  qiyong: int = 1):
    conn = db.get_conn()
    try:
        if not tui_song_shijian.strip():
            return {"ok": False, "msg": "推送时间不能为空"}
        if not jie_shou_ren.strip():
            return {"ok": False, "msg": "接收人不能为空"}
        conn.execute(
            "UPDATE tui_song_peizhi SET tui_song_shijian=?, "
            "jie_shou_ren=?, qiyong=? WHERE id=?",
            (tui_song_shijian, jie_shou_ren, 1 if qiyong else 0, id),
        )
        conn.commit()
        return {"ok": True, "msg": "推送配置已更新"}
    finally:
        conn.close()


@router.get("/peizhi_delete")
def pei_zhi_delete(request: Request, id: int = 0):
    conn = db.get_conn()
    try:
        hang = conn.execute(
            "SELECT id FROM tui_song_peizhi WHERE id = ?", (id,)
        ).fetchone()
        if not hang:
            return {"ok": False, "msg": "推送配置不存在"}
        conn.execute("DELETE FROM tui_song_peizhi WHERE id = ?", (id,))
        conn.commit()
        return {"ok": True, "msg": "推送配置已删除"}
    finally:
        conn.close()

from app.services import ribao_service

@router.get("/huizong")
def ri_bao_hui_zong(request: Request, kaishi: str = "", jieshu: str = ""):
    # 日报区间汇总
    conn = db.get_conn()
    try:
        data = ribao_service.ri_bao_hui_zong(conn, kaishi, jieshu)
        if data is None:
            return {"ok": False, "msg": "请先选日报的起止日期"}
        return {"ok": True, "data": data}
    finally:
        conn.close()


@router.get("/peizhihuizong")
def pei_zhi_hui_zong(request: Request):
    # 推送配置汇总
    conn = db.get_conn()
    try:
        data = ribao_service.tui_song_pei_zhi_hui_zong(conn)
        return {"ok": True, "data": data}
    finally:
        conn.close()