"""dengji_dan、dengji_ziLiao、dengji_wenJian 三张表访问。"""

import os
import uuid
from typing import List, Optional

from app.db import get_conn, UPLOAD_DIR
from app.common.bianHao import now_str


# ---------- 申请单 ----------

def get_dengji(dengji_id: int) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM dengji_dan WHERE id = ?", (dengji_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_dengji_by_danHao(danHao: str) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM dengji_dan WHERE danHao = ?", (danHao,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def count_active_by_daima(daima: str) -> int:
    """同一信用代码在待审核/审核中/已通过状态下不允许重复提交。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan "
            "WHERE tongYiSheHuiXinYongDaiMa = ? "
            "AND zhuangTai IN ('daiShenHe', 'shenHeZhong', 'yiTongGuo')",
            (daima,),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def count_by_zhuangTai() -> List[dict]:
    """申请单按状态分布，看板补充维度。"""
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT zhuangTai AS name, COUNT(*) AS value "
            "FROM dengji_dan GROUP BY zhuangTai"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def list_bianGeng_riZhi(dengji_id: int) -> List[dict]:
    """申请单的字段级修改留痕，详情页用。"""
    from app.dao.dengji_bianGeng_dao import list_by_dengji
    return list_by_dengji(dengji_id)


def count_today() -> int:
    """今天提交的申请数。"""
    import datetime
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan "
            "WHERE tiJiaoShiJian LIKE ?",
            (datetime.datetime.now().strftime("%Y-%m-%d") + "%",),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def add_dengji(data: dict) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO dengji_dan (danHao, danWeiMingCheng, "
            "tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, "
            "lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, "
            "zhuangTai, tianBaoZhuangTai, tiJiaoRen, tiJiaoShiJian, "
            "shenHeJieDuan) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (data["danHao"], data["danWeiMingCheng"], data["daima"],
             data["zhuTiLeiXing"], data["hangYe"], data["guiShuDi"],
             data["lianXiRen"], data["lianXiDianHua"], data["youXiang"],
             data["danWeiJieShao"], data["zhuangTai"],
             data["tianBaoZhuangTai"], data["tiJiaoRen"],
             data["tiJiaoShiJian"], data["shenHeJieDuan"]),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_dengji(dengji_id: int, data: dict) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE dengji_dan SET danWeiMingCheng = ?, "
            "tongYiSheHuiXinYongDaiMa = ?, zhuTiLeiXing = ?, "
            "hangYe = ?, guiShuDi = ?, lianXiRen = ?, "
            "lianXiDianHua = ?, youXiang = ?, danWeiJieShao = ? "
            "WHERE id = ? AND zhuangTai = 'daiShenHe'",
            (data["danWeiMingCheng"], data["tongYiSheHuiXinYongDaiMa"],
             data["zhuTiLeiXing"],
             data["hangYe"], data["guiShuDi"], data["lianXiRen"],
             data["lianXiDianHua"], data["youXiang"],
             data["danWeiJieShao"], dengji_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def chehui_dengji(dengji_id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE dengji_dan SET zhuangTai = 'yiCheHui' "
            "WHERE id = ? AND zhuangTai = 'daiShenHe'",
            (dengji_id,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def update_dengji_status(dengji_id: int, zhuangTai: str) -> str:
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE dengji_dan SET zhuangTai = ? WHERE id = ?",
            (zhuangTai, dengji_id),
        )
        conn.commit()
        return zhuangTai
    finally:
        conn.close()


def update_dengji_jieduan(dengji_id: int, xuHao: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE dengji_dan SET shenHeJieDuan = ? WHERE id = ?",
            (xuHao, dengji_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def mark_guidang(dengji_id: int, bianHao: str) -> None:
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE dengji_dan SET guiDangShiJian = ? WHERE id = ?",
            (now_str(), dengji_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_dengji(dengji_id: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM dengji_dan WHERE id = ? AND zhuangTai = 'yiCheHui'",
            (dengji_id,),
        )
        if cur.rowcount == 0:
            # 没撤回过的申请管理员也能删，走另一条语句
            cur = conn.execute(
                "DELETE FROM dengji_dan WHERE id = ?", (dengji_id,)
            )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def list_dengji(mingCheng: str = "", daima: str = "", leixing: str = "",
                hangYe: str = "", diFang: str = "", zhuangTai: str = "",
                tianBaoZhuangTai: str = "", kaishi: str = "",
                jieshu: str = "", suoshuYongHu: str = "",
                ye: int = 1, da_xiao: int = 10) -> dict:
    where = []
    params = []
    if mingCheng:
        where.append("danWeiMingCheng LIKE ?")
        params.append(f"%{mingCheng}%")
    if daima:
        where.append("tongYiSheHuiXinYongDaiMa LIKE ?")
        params.append(f"%{daima}%")
    if leixing:
        where.append("zhuTiLeiXing = ?")
        params.append(leixing)
    if hangYe:
        where.append("hangYe = ?")
        params.append(hangYe)
    if diFang:
        where.append("guiShuDi = ?")
        params.append(diFang)
    if zhuangTai:
        where.append("zhuangTai = ?")
        params.append(zhuangTai)
    if tianBaoZhuangTai:
        where.append("tianBaoZhuangTai = ?")
        params.append(tianBaoZhuangTai)
    if kaishi:
        where.append("tiJiaoShiJian >= ?")
        params.append(kaishi)
    if jieshu:
        where.append("tiJiaoShiJian <= ?")
        params.append(jieshu + " 23:59:59")
    if suoshuYongHu:
        where.append("tiJiaoRen = ?")
        params.append(suoshuYongHu)

    cond = ("WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    try:
        total = conn.execute(
            f"SELECT COUNT(*) AS c FROM dengji_dan {cond}", params
        ).fetchone()["c"]
        rows = conn.execute(
            f"SELECT * FROM dengji_dan {cond} ORDER BY id DESC "
            f"LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"list": [dict(r) for r in rows], "total": total,
                "ye": ye, "daXiao": da_xiao}
    finally:
        conn.close()


# ---------- 填报资料 ----------

def get_ziLiao(dengji_id: int) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM dengji_ziLiao WHERE dengjiId = ?",
            (dengji_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def save_ziLiao(dengji_id: int, qiYe: str, jiGou: str,
                tianBaoShiJian: str) -> bool:
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO dengji_ziLiao (dengjiId, qiYeZiLiao, "
            "jiGouZiLiao, tianBaoShiJian) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(dengjiId) DO UPDATE SET qiYeZiLiao = ?, "
            "jiGouZiLiao = ?, tianBaoShiJian = ?",
            (dengji_id, qiYe, jiGou, tianBaoShiJian,
             qiYe, jiGou, tianBaoShiJian),
        )
        conn.execute(
            "UPDATE dengji_dan SET tianBaoZhuangTai = 'yiTianBao' "
            "WHERE id = ?", (dengji_id,)
        )
        conn.commit()
        return True
    finally:
        conn.close()


# ---------- 资质材料 ----------

def add_wenJian(dengji_id: int, mingCheng: str, leiXing: str,
                xing: str, dao: str, shangChuanRen: str,
                shangChuanShiJian: str) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO dengji_wenJian (dengjiId, wenJianMingCheng, "
            "wenJianLeiXing, wenJianXing, wenJianDao, daoRuShiJian, "
            "shangChuanRen) VALUES (?,?,?,?,?,?,?)",
            (dengji_id, mingCheng, leiXing, xing, dao, shangChuanShiJian,
             shangChuanRen),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_wenJian(dengji_id: int) -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM dengji_wenJian WHERE dengjiId = ? "
            "ORDER BY id", (dengji_id,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_wenJian(wenJian_id: int) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM dengji_wenJian WHERE id = ?", (wenJian_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def wenJian_name_exists(dengji_id: int, mingCheng: str) -> bool:
    """同一申请单下材料名不能重复。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_wenJian "
            "WHERE dengjiId = ? AND wenJianMingCheng = ?",
            (dengji_id, mingCheng),
        ).fetchone()
        return row["c"] > 0
    finally:
        conn.close()


def has_leixing(dengji_id: int, leiXing: str) -> bool:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_wenJian "
            "WHERE dengjiId = ? AND wenJianLeiXing = ?",
            (dengji_id, leiXing),
        ).fetchone()
        return row["c"] > 0
    finally:
        conn.close()


def delete_wenJian(wenJian_id: int) -> Optional[str]:
    """删记录并返回文件路径，文件删不成就留着也行，记录先清掉。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT wenJianDao FROM dengji_wenJian WHERE id = ?",
            (wenJian_id,),
        ).fetchone()
        if not row:
            return None
        dao = row["wenJianDao"]
        conn.execute("DELETE FROM dengji_wenJian WHERE id = ?",
                     (wenJian_id,))
        conn.commit()
        return dao
    finally:
        conn.close()


def save_upload_file(file_bytes: bytes, original_name: str) -> str:
    """落盘到 data/uploads，文件名加随机前缀防重名。"""
    ext = os.path.splitext(original_name)[1].lower()
    saved = uuid.uuid4().hex[:12] + ext
    dao = UPLOAD_DIR / saved
    dao.write_bytes(file_bytes)
    return str(dao)
