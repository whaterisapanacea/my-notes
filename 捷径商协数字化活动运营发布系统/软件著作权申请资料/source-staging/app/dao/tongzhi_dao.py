from app.db import get_conn


def add(biao_ti, nei_rong, lei_xing, huodong_id, fa_tiao_ren, now_str):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO tongzhi (biao_ti, nei_rong, tui_song_lei_xing,"
            " tui_song_huo_dong_id, tui_song_shijian, zhuang_tai,"
            " fa_tiao_ren, create_time)"
            " VALUES (?, ?, ?, ?, ?, '已推送', ?, ?)",
            (biao_ti, nei_rong, lei_xing, huodong_id or None,
             now_str, fa_tiao_ren, now_str),
        )
        conn.commit()
        return conn.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]
    finally:
        conn.close()


def list_page(biao_ti="", ye=1, da_xiao=10):
    where = ""
    params = []
    if biao_ti:
        where = " WHERE biao_ti LIKE ?"
        params.append("%" + biao_ti + "%")
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM tongzhi" + where, params
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT t.*, h.ming_cheng AS huodong_ming_cheng"
            " FROM tongzhi t LEFT JOIN huodong h"
            " ON t.tui_song_huo_dong_id = h.id" + where +
            " ORDER BY t.create_time DESC LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def find_by_id(tongzhi_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM tongzhi WHERE id = ?", (tongzhi_id,)
        ).fetchone()
    finally:
        conn.close()


def void(tongzhi_id):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE tongzhi SET zhuang_tai = '已作废' WHERE id = ?",
            (tongzhi_id,),
        )
        conn.commit()
    finally:
        conn.close()


def count_by_huodong(huodong_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM tongzhi"
            " WHERE tui_song_huo_dong_id = ? AND zhuang_tai = '已推送'",
            (huodong_id,),
        ).fetchone()[0]
    finally:
        conn.close()


def count_by_type():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT tui_song_lei_xing, COUNT(*) AS cnt FROM tongzhi"
            " GROUP BY tui_song_lei_xing"
        ).fetchall()
        return {r["tui_song_lei_xing"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def recent(ye=1, da_xiao=10):
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT id, biao_ti, tui_song_lei_xing, tui_song_shijian,"
            " zhuang_tai FROM tongzhi"
            " ORDER BY create_time DESC LIMIT ? OFFSET ?",
            (da_xiao, (ye - 1) * da_xiao),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_today():
    # 今日推送数，看板通知卡片用
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM tongzhi"
            " WHERE create_time >= date('now','localtime')"
        ).fetchone()[0]
    finally:
        conn.close()


def count_active():
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM tongzhi WHERE zhuang_tai = '已推送'"
        ).fetchone()[0]
    finally:
        conn.close()
