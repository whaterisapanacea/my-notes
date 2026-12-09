from app.db import get_conn


def create(user_id, now_str):
    import uuid
    token = uuid.uuid4().hex
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO sys_session (token, user_id, create_time)"
            " VALUES (?, ?, ?)",
            (token, user_id, now_str),
        )
        conn.commit()
        return token
    finally:
        conn.close()


def find_by_token(token):
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT s.*, u.username, u.ming_cheng, u.role, u.zhuang_tai"
            " FROM sys_session s JOIN sys_user u ON s.user_id = u.id"
            " WHERE s.token = ? AND u.zhuang_tai = 1",
            (token,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def delete_by_user(user_id):
    conn = get_conn()
    try:
        conn.execute(
            "DELETE FROM sys_session WHERE user_id = ?", (user_id,)
        )
        conn.commit()
    finally:
        conn.close()


def delete_by_token(token):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM sys_session WHERE token = ?",
                     (token,))
        conn.commit()
    finally:
        conn.close()


def count_by_user(user_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM sys_session WHERE user_id = ?",
            (user_id,),
        ).fetchone()[0]
    finally:
        conn.close()


def purge_expired(days=7):
    # 过期会话清掉，sys_session 表不会无限膨胀
    conn = get_conn()
    try:
        conn.execute(
            "DELETE FROM sys_session"
            " WHERE create_time < datetime('now','localtime',"
            " '-%d days')" % days
        )
        conn.commit()
    finally:
        conn.close()
