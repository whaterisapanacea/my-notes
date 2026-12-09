from app.db import get_conn


def list_page(ming_cheng="", ye=1, da_xiao=10):
    where = ""
    params = []
    if ming_cheng:
        where = " WHERE ming_cheng LIKE ?"
        params.append("%" + ming_cheng + "%")
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM fenlei" + where, params
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT f.*, (SELECT COUNT(*) FROM huodong h"
            " WHERE h.fenlei_id = f.id) AS huodong_count"
            " FROM fenlei f" + where +
            " ORDER BY f.pai_xu, f.id LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def find_by_id(fenlei_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM fenlei WHERE id = ?", (fenlei_id,)
        ).fetchone()
    finally:
        conn.close()


def find_by_name(name):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM fenlei WHERE ming_cheng = ?", (name,)
        ).fetchone()
    finally:
        conn.close()


def add(name, pai_xu, qiyong):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO fenlei (ming_cheng, pai_xu, qiyong, create_time)"
            " VALUES (?, ?, ?, datetime('now','localtime'))",
            (name, pai_xu, qiyong),
        )
        conn.commit()
        return conn.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]
    finally:
        conn.close()


def update(fenlei_id, name, pai_xu, qiyong):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE fenlei SET ming_cheng = ?, pai_xu = ?, qiyong = ?"
            " WHERE id = ?",
            (name, pai_xu, qiyong, fenlei_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete(fenlei_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM fenlei WHERE id = ?", (fenlei_id,))
        conn.commit()
    finally:
        conn.close()


def count_huodong_by_fenlei(fenlei_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM huodong WHERE fenlei_id = ?",
            (fenlei_id,),
        ).fetchone()[0]
    finally:
        conn.close()


def public_names():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT id, ming_cheng FROM fenlei WHERE qiyong = 1"
            " ORDER BY pai_xu, id"
        ).fetchall()
        return [{"id": r["id"], "ming_cheng": r["ming_cheng"]}
                for r in rows]
    finally:
        conn.close()


def count_all():
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM fenlei WHERE qiyong = 1"
        ).fetchone()[0]
    finally:
        conn.close()


def move_order(fenlei_id, direction):
    # 上下移调整分类排序
    row = find_by_id(fenlei_id)
    if not row:
        return None
    target_id = fenlei_id + direction
    target = find_by_id(target_id)
    if not target:
        return None
    conn = get_conn()
    try:
        swap = row["pai_xu"], target["pai_xu"]
        conn.execute(
            "UPDATE fenlei SET pai_xu = ? WHERE id = ?",
            (swap[1], fenlei_id),
        )
        conn.execute(
            "UPDATE fenlei SET pai_xu = ? WHERE id = ?",
            (swap[0], target_id),
        )
        conn.commit()
        return True
    finally:
        conn.close()
