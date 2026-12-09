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
            "SELECT COUNT(*) FROM moban" + where, params
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT m.*, (SELECT COUNT(*) FROM moban_field mf"
            " WHERE mf.moban_id = m.id) AS field_count"
            " FROM moban m" + where +
            " ORDER BY m.id DESC LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def find_by_id(moban_id):
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM moban WHERE id = ?", (moban_id,)
        ).fetchone()
        if not row:
            return None
        row = dict(row)
        fields = conn.execute(
            "SELECT * FROM moban_field WHERE moban_id = ?"
            " ORDER BY xu_hao, id",
            (moban_id,),
        ).fetchall()
        row["fields"] = [dict(f) for f in fields]
        return row
    finally:
        conn.close()


def find_by_name(name):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM moban WHERE ming_cheng = ?", (name,)
        ).fetchone()
    finally:
        conn.close()


def add(name, fan_wei, gai_lue, fields):
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO moban (ming_cheng, shi_yong_fan_wei, gai_lue,"
            " update_time, create_time)"
            " VALUES (?, ?, ?, datetime('now','localtime'),"
            " datetime('now','localtime'))",
            (name, fan_wei, gai_lue),
        )
        moban_id = cur.lastrowid
        for f in fields:
            conn.execute(
                "INSERT INTO moban_field (moban_id,"
                " zi_ding_yi_ming_cheng, lei_xing, bi_xu, xu_hao,"
                " dan_xuan, xuan_xiang)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (moban_id, f["zi_ding_yi_ming_cheng"], f["lei_xing"],
                 f["bi_xu"], f["xu_hao"], f.get("dan_xuan", ""),
                 f.get("xuan_xiang", "")),
            )
        conn.commit()
        return moban_id
    finally:
        conn.close()


def update(moban_id, name, fan_wei, gai_lue, fields):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE moban SET ming_cheng = ?, shi_yong_fan_wei = ?,"
            " gai_lue = ?, update_time = datetime('now','localtime')"
            " WHERE id = ?",
            (name, fan_wei, gai_lue, moban_id),
        )
        conn.execute(
            "DELETE FROM moban_field WHERE moban_id = ?", (moban_id,)
        )
        for f in fields:
            conn.execute(
                "INSERT INTO moban_field (moban_id,"
                " zi_ding_yi_ming_cheng, lei_xing, bi_xu, xu_hao,"
                " dan_xuan, xuan_xiang)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (moban_id, f["zi_ding_yi_ming_cheng"], f["lei_xing"],
                 f["bi_xu"], f["xu_hao"], f.get("dan_xuan", ""),
                 f.get("xuan_xiang", "")),
            )
        conn.commit()
    finally:
        conn.close()


def delete(moban_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM moban_field WHERE moban_id = ?",
                     (moban_id,))
        conn.execute("DELETE FROM moban WHERE id = ?", (moban_id,))
        conn.commit()
    finally:
        conn.close()


def count_usage(moban_id):
    # 模板被活动用着就不能删，删了活动报名页就空了
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM huodong WHERE moban_id = ?",
            (moban_id,),
        ).fetchone()[0]
    finally:
        conn.close()


def field_names(moban_id):
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT zi_ding_yi_ming_cheng, lei_xing FROM moban_field"
            " WHERE moban_id = ? ORDER BY xu_hao",
            (moban_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_all():
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM moban"
        ).fetchone()[0]
    finally:
        conn.close()
