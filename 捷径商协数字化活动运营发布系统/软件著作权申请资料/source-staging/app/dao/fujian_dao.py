from app.db import get_conn


def add(huodong_id, wen_jian_ming, lei_xing, da_xiao,
        shang_chuan_ren, now_str):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO fujian (huodong_id, wen_jian_ming, lei_xing,"
            " da_xiao, shang_chuan_ren, upload_time)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (huodong_id, wen_jian_ming, lei_xing, da_xiao,
             shang_chuan_ren, now_str),
        )
        conn.commit()
        return conn.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]
    finally:
        conn.close()


def list_page(huodong_id=0, wen_jian_ming="", ye=1, da_xiao=50):
    where = " WHERE 1=1"
    params = []
    if huodong_id:
        where += " AND f.huodong_id = ?"
        params.append(huodong_id)
    if wen_jian_ming:
        where += " AND f.wen_jian_ming LIKE ?"
        params.append("%" + wen_jian_ming + "%")
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM fujian f" + where, params
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT f.*, h.ming_cheng AS huodong_ming_cheng"
            " FROM fujian f LEFT JOIN huodong h ON f.huodong_id = h.id" +
            where + " ORDER BY f.upload_time DESC LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def find_by_id(fujian_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM fujian WHERE id = ?", (fujian_id,)
        ).fetchone()
    finally:
        conn.close()


def delete(fujian_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM fujian WHERE id = ?", (fujian_id,))
        conn.commit()
    finally:
        conn.close()


def count_by_type():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT lei_xing, COUNT(*) AS cnt FROM fujian"
            " GROUP BY lei_xing"
        ).fetchall()
        return {r["lei_xing"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def total_size():
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COALESCE(SUM(da_xiao), 0) FROM fujian"
        ).fetchone()[0]
    finally:
        conn.close()


def recent(ye=1, da_xiao=10):
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT f.id, h.ming_cheng AS huodong_ming_cheng,"
            " f.wen_jian_ming, f.lei_xing, f.da_xiao,"
            " f.upload_time"
            " FROM fujian f LEFT JOIN huodong h ON f.huodong_id = h.id"
            " ORDER BY f.upload_time DESC LIMIT ? OFFSET ?",
            (da_xiao, (ye - 1) * da_xiao),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
