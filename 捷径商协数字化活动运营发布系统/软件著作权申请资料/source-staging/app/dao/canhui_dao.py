from app.db import get_conn


def list_page(huodong_id=0, xing_ming="", dan_wei="",
              qian_dao="", ye=1, da_xiao=15):
    where = " WHERE 1=1"
    params = []
    if huodong_id:
        where += " AND c.huodong_id = ?"
        params.append(huodong_id)
    if xing_ming:
        where += " AND c.xing_ming LIKE ?"
        params.append("%" + xing_ming + "%")
    if dan_wei:
        where += " AND c.dan_wei LIKE ?"
        params.append("%" + dan_wei + "%")
    if qian_dao:
        where += " AND c.qian_dao_zhuang_tai = ?"
        params.append(qian_dao)
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM canhui c" + where, params
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT c.*, h.ming_cheng AS huodong_ming_cheng"
            " FROM canhui c LEFT JOIN huodong h ON c.huodong_id = h.id" +
            where + " ORDER BY c.id LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def find_by_id(canhui_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT c.*, h.ming_cheng AS huodong_ming_cheng"
            " FROM canhui c LEFT JOIN huodong h ON c.huodong_id = h.id"
            " WHERE c.id = ?",
            (canhui_id,),
        ).fetchone()
    finally:
        conn.close()


def find_by_phone(huodong_id, phone):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM canhui WHERE huodong_id = ?"
            " AND shou_ji_phone = ?",
            (huodong_id, phone),
        ).fetchone()
    finally:
        conn.close()


def add(huodong_id, xing_ming, dan_wei, phone, now_str):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO canhui (huodong_id, xing_ming, dan_wei,"
            " shou_ji_phone, qian_dao_zhuang_tai, create_time)"
            " VALUES (?, ?, ?, ?, '未签到', ?)",
            (huodong_id, xing_ming, dan_wei, phone, now_str),
        )
        conn.commit()
        return conn.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]
    finally:
        conn.close()


def signin(canhui_id, he_xiao_ren, now_str):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE canhui SET qian_dao_zhuang_tai = '已签到',"
            " qian_dao_shijian = ?, he_xiao_ren = ? WHERE id = ?",
            (now_str, he_xiao_ren, canhui_id),
        )
        conn.commit()
    finally:
        conn.close()


def unsignin(canhui_id):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE canhui SET qian_dao_zhuang_tai = '未签到',"
            " qian_dao_shijian = NULL, he_xiao_ren = NULL WHERE id = ?",
            (canhui_id,),
        )
        conn.commit()
    finally:
        conn.close()


def void(canhui_id):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE canhui SET qian_dao_zhuang_tai = '已作废',"
            " void_time = datetime('now','localtime') WHERE id = ?",
            (canhui_id,),
        )
        conn.commit()
    finally:
        conn.close()


def count_by_huodong(huodong_id):
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT qian_dao_zhuang_tai, COUNT(*) AS cnt FROM canhui"
            " WHERE huodong_id = ? GROUP BY qian_dao_zhuang_tai",
            (huodong_id,),
        ).fetchall()
        return {r["qian_dao_zhuang_tai"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def export_rows(huodong_id=0):
    where = ""
    params = []
    if huodong_id:
        where = " WHERE c.huodong_id = ?"
        params = [huodong_id]
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT c.id, h.ming_cheng AS huodong_ming_cheng,"
            " c.xing_ming, c.dan_wei, c.shou_ji_phone,"
            " c.qian_dao_zhuang_tai, c.qian_dao_shijian,"
            " c.he_xiao_ren, c.void_time"
            " FROM canhui c LEFT JOIN huodong h ON c.huodong_id = h.id" +
            where + " ORDER BY c.id",
            params,
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def batch_find_by_phones(huodong_id, phones):
    # 批量签到用：一次把名单里的手机号全查出来
    if not phones:
        return []
    marks = ",".join("?" * len(phones))
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM canhui WHERE huodong_id = ?"
            " AND shou_ji_phone IN (%s)" % marks,
            [huodong_id] + list(phones),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_signed_total():
    # 累计签到人数，看板总卡片用
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM canhui WHERE qian_dao_zhuang_tai = '已签到'"
        ).fetchone()[0]
    finally:
        conn.close()


def count_today():
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM canhui"
            " WHERE qian_dao_shijian >= date('now','localtime')"
            " AND qian_dao_zhuang_tai = '已签到'"
        ).fetchone()[0]
    finally:
        conn.close()


def count_voided():
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM canhui WHERE qian_dao_zhuang_tai = '已作废'"
        ).fetchone()[0]
    finally:
        conn.close()
