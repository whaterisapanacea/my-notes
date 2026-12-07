"""shenHe_liuCheng 流程配置与 shenHe_jieDuan 审核记录访问。"""

from typing import List, Optional

from app.db import get_conn


# ---------- 流程配置 ----------

def list_liuCheng() -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM shenHe_liuCheng ORDER BY xuHao"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def list_jieDuan_by_reviewer(reviewer_id: int) -> List[dict]:
    """某审核员审过的全部记录。"""
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT j.*, d.danHao, d.danWeiMingCheng "
            "FROM shenHe_jieDuan j "
            "JOIN dengji_dan d ON d.id = j.dengjiId "
            "WHERE j.shenHeRenId = ? ORDER BY j.id DESC",
            (reviewer_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_next_jieDuan(current_xuHao: int) -> Optional[dict]:
    """取当前环节之后的下一个环节，没有则返回 None 表示已是末环节。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM shenHe_liuCheng WHERE xuHao > ? "
            "ORDER BY xuHao LIMIT 1", (current_xuHao,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_jieDuan_by_xuHao(xuHao: int) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM shenHe_liuCheng WHERE xuHao = ?", (xuHao,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def save_liuCheng(xuHao: int, huanJieMingCheng: str,
                  shenHeRenId, beiZhu: str = "") -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO shenHe_liuCheng (xuHao, huanJieMingCheng, "
            "shenHeRenId, beiZhu) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(xuHao) DO UPDATE SET "
            "huanJieMingCheng = ?, shenHeRenId = ?, beiZhu = ?",
            (xuHao, huanJieMingCheng, shenHeRenId, beiZhu,
             huanJieMingCheng, shenHeRenId, beiZhu),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def jieDuan_in_use(xuHao: int) -> bool:
    """该环节是否被在办申请引用，删流程前先查。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan "
            "WHERE zhuangTai = 'shenHeZhong' AND shenHeJieDuan = ?",
            (xuHao,),
        ).fetchone()
        return row["c"] > 0
    finally:
        conn.close()


def delete_liuCheng(xuHao: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM shenHe_liuCheng WHERE xuHao = ?", (xuHao,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# ---------- 审核记录 ----------

def add_jieDuan(dengji_id: int, xuHao: int, huanJie: str,
                shenHeRen: str, shenHeRenId, yiJian: str,
                jieGuo: str, boHuiYuanYin: str, shiJian: str) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO shenHe_jieDuan (dengjiId, huanJieXuHao, "
            "huanJieMingCheng, shenHeRen, shenHeRenId, shenHeYiJian, "
            "jieGuo, boHuiYuanYin, shenHeShiJian) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (dengji_id, xuHao, huanJie, shenHeRen, shenHeRenId,
             yiJian, jieGuo, boHuiYuanYin, shiJian),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_jieDuan(dengji_id: int) -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM shenHe_jieDuan WHERE dengjiId = ? "
            "ORDER BY huanJieXuHao", (dengji_id,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def daiBan_list(reviewer_id: int, is_admin: bool) -> List[dict]:
    """待办：审核中、当前环节等于该环节序号的申请单。

    审核员只看指派给自己的环节；管理员看全部。
    """
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT d.id, d.danHao, d.danWeiMingCheng, "
            "d.tongYiSheHuiXinYongDaiMa, d.zhuTiLeiXing, d.hangYe, "
            "d.guiShuDi, d.tianBaoZhuangTai, d.shenHeJieDuan, "
            "d.tiJiaoShiJian, l.huanJieMingCheng, u.xingMing "
            "FROM dengji_dan d "
            "JOIN shenHe_liuCheng l ON l.xuHao = d.shenHeJieDuan "
            "LEFT JOIN sys_user u ON u.id = l.shenHeRenId "
            "WHERE d.zhuangTai = 'shenHeZhong' "
            + ("AND l.shenHeRenId = ?" if not is_admin else "")
            + " ORDER BY d.tiJiaoShiJian",
            ([reviewer_id] if not is_admin else []),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_today_shenHe() -> int:
    """今天发生的审核动作数（通过+驳回），看板用。"""
    import datetime
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM shenHe_jieDuan "
            "WHERE shenHeShiJian LIKE ?",
            (datetime.datetime.now().strftime("%Y-%m-%d") + "%",),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def count_by_reviewer() -> List[dict]:
    """审核员工作量：按人统计通过/驳回数，看板用。"""
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT shenHeRen AS name, "
            "SUM(CASE WHEN jieGuo = 'tongguo' THEN 1 ELSE 0 END) AS tongguo, "
            "SUM(CASE WHEN jieGuo = 'bohui' THEN 1 ELSE 0 END) AS bohui, "
            "COUNT(*) AS total FROM shenHe_jieDuan "
            "WHERE shenHeRen != '' GROUP BY shenHeRen "
            "ORDER BY total DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_material_rate() -> dict:
    """材料齐全率：已归档申请里必传材料传齐的比例。"""
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan WHERE zhuangTai = 'yiTongGuo'"
        ).fetchone()["c"]
        if not total:
            return {"rate": 0, "total": 0}
        ready = 0
        rows = conn.execute(
            "SELECT id, zhuTiLeiXing FROM dengji_dan "
            "WHERE zhuangTai = 'yiTongGuo'"
        ).fetchall()
        for r in rows:
            uploaded = conn.execute(
                "SELECT COUNT(*) AS c FROM dengji_wenJian WHERE dengjiId = ?",
                (r["id"],),
            ).fetchone()["c"]
            if uploaded > 0:
                ready += 1
        return {"rate": round(ready / total * 100, 1), "total": total}
    finally:
        conn.close()


def daiBan_count_all() -> int:
    """全部待办数，导航角标用。"""
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan WHERE zhuangTai = 'shenHeZhong'"
        ).fetchone()["c"]
    finally:
        conn.close()


def count_passed() -> int:
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan WHERE zhuangTai = 'yiTongGuo'"
        ).fetchone()["c"]
    finally:
        conn.close()


def count_boHui() -> int:
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan WHERE zhuangTai = 'yiBoHui'"
        ).fetchone()["c"]
    finally:
        conn.close()
