from app.db import get_conn


def find_by_username(username):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM sys_user WHERE username = ?", (username,)
        ).fetchone()
    finally:
        conn.close()


def find_by_id(user_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM sys_user WHERE id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()


def list_page(ming_cheng="", ye=1, da_xiao=10):
    where = ""
    params = []
    if ming_cheng:
        where = " WHERE ming_cheng LIKE ?"
        params.append("%" + ming_cheng + "%")
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM sys_user" + where, params
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT id, username, ming_cheng, role, zhuang_tai, last_login,"
            " create_time FROM sys_user" + where +
            " ORDER BY id DESC LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def add(username, password_hash, ming_cheng, role):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO sys_user (username, password_hash, ming_cheng,"
            " role, zhuang_tai, create_time)"
            " VALUES (?, ?, ?, ?, 1, datetime('now','localtime'))",
            (username, password_hash, ming_cheng, role),
        )
        conn.commit()
        return conn.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]
    finally:
        conn.close()


def update(user_id, ming_cheng, role, password_hash, zhuang_tai):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE sys_user SET ming_cheng = ?, role = ?,"
            " password_hash = ?, zhuang_tai = ? WHERE id = ?",
            (ming_cheng, role, password_hash, zhuang_tai, user_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete(user_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM sys_user WHERE id = ?", (user_id,))
        conn.execute("DELETE FROM sys_session WHERE user_id = ?",
                     (user_id,))
        conn.commit()
    finally:
        conn.close()


def count_admins():
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM sys_user WHERE role = '管理员'"
        ).fetchone()[0]
    finally:
        conn.close()


def touch_last_login(user_id):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE sys_user SET last_login = datetime('now','localtime')"
            " WHERE id = ?",
            (user_id,),
        )
        conn.commit()
    finally:
        conn.close()


def count_by_role():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT role, COUNT(*) AS cnt FROM sys_user GROUP BY role"
        ).fetchall()
        return {r["role"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def count_today_login():
    # 今日登录过的账号数
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM sys_user"
            " WHERE last_login >= date('now','localtime')"
        ).fetchone()[0]
    finally:
        conn.close()


def active_count():
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM sys_user WHERE zhuang_tai = 1"
        ).fetchone()[0]
    finally:
        conn.close()
