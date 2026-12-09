from app.db import get_conn


def build_where(ming_cheng="", fenlei_id=0, zhuang_tai="",
                start="", end=""):
    # 查询条件拼装，条件多的时候集中在一处改，免得散落各处漏改
    # 列名都要带 h. 前缀，不然和 fenlei 联表时撞名
    where = " WHERE 1=1"
    params = []
    if ming_cheng:
        where += " AND h.ming_cheng LIKE ?"
        params.append("%" + ming_cheng + "%")
    if fenlei_id:
        where += " AND h.fenlei_id = ?"
        params.append(fenlei_id)
    if zhuang_tai:
        where += " AND h.zhuang_tai = ?"
        params.append(zhuang_tai)
    if start:
        where += " AND h.kaishi_shijian >= ?"
        params.append(start)
    if end:
        where += " AND h.kaishi_shijian <= ?"
        params.append(end + " 23:59")
    return where, params


def list_page(ming_cheng="", fenlei_id=0, zhuang_tai="",
              start="", end="", ye=1, da_xiao=10):
    where, params = build_where(ming_cheng, fenlei_id, zhuang_tai,
                                start, end)
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM huodong h" + where, params
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT h.*, f.ming_cheng AS fenlei_ming_cheng,"
            " (SELECT COUNT(*) FROM baoming b WHERE b.huodong_id = h.id)"
            " AS bao_ming_count,"
            " (SELECT COUNT(*) FROM baoming b WHERE b.huodong_id = h.id"
            " AND b.zhuang_tai = '通过') AS tong_guo_count,"
            " (SELECT COUNT(*) FROM baoming b WHERE b.huodong_id = h.id"
            " AND b.zhuang_tai = '待审核') AS dai_shen_count,"
            " (SELECT COUNT(*) FROM baoming b WHERE b.huodong_id = h.id"
            " AND b.zhuang_tai = '驳回') AS bo_hui_count"
            " FROM huodong h LEFT JOIN fenlei f ON h.fenlei_id = f.id" +
            where + " ORDER BY h.kaishi_shijian DESC LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def find_by_id(huodong_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT h.*, f.ming_cheng AS fenlei_ming_cheng"
            " FROM huodong h LEFT JOIN fenlei f ON h.fenlei_id = f.id"
            " WHERE h.id = ?",
            (huodong_id,),
        ).fetchone()
    finally:
        conn.close()


def add(ming_cheng, fenlei_id, kaishi, jieshu, di_zhi, jianjie,
        shang_xian, moban_id):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO huodong (ming_cheng, fenlei_id, kaishi_shijian,"
            " jieshu_shijian, di_zhi, jianjie, bao_ming_shang_xian,"
            " moban_id, zhuang_tai, create_time)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, '草稿',"
            " datetime('now','localtime'))",
            (ming_cheng, fenlei_id or None, kaishi, jieshu, di_zhi,
             jianjie, shang_xian, moban_id or None),
        )
        conn.commit()
        return conn.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]
    finally:
        conn.close()


def update_fields(huodong_id, ming_cheng, fenlei_id, kaishi, jieshu,
                  di_zhi, jianjie, shang_xian):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE huodong SET ming_cheng = ?, fenlei_id = ?,"
            " kaishi_shijian = ?, jieshu_shijian = ?, di_zhi = ?,"
            " jianjie = ?, bao_ming_shang_xian = ? WHERE id = ?",
            (ming_cheng, fenlei_id or None, kaishi, jieshu, di_zhi,
             jianjie, shang_xian, huodong_id),
        )
        conn.commit()
    finally:
        conn.close()


def update_status(huodong_id, zhuang_tai, publish_time=None):
    conn = get_conn()
    try:
        if publish_time is None:
            conn.execute(
                "UPDATE huodong SET zhuang_tai = ? WHERE id = ?",
                (zhuang_tai, huodong_id),
            )
        else:
            conn.execute(
                "UPDATE huodong SET zhuang_tai = ?, publish_time = ?"
                " WHERE id = ?",
                (zhuang_tai, publish_time, huodong_id),
            )
        conn.commit()
    finally:
        conn.close()


def delete(huodong_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM huodong WHERE id = ?", (huodong_id,))
        conn.commit()
    finally:
        conn.close()


def public_list(ye=1, da_xiao=20):
    # 活动大厅只放已发布和进行中的，按开始时间倒序
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM huodong"
            " WHERE zhuang_tai IN ('已发布', '进行中')"
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT h.*, f.ming_cheng AS fenlei_ming_cheng,"
            " (SELECT COUNT(*) FROM baoming b WHERE b.huodong_id = h.id"
            " AND b.zhuang_tai IN ('待审核', '通过')) AS bao_ming_count,"
            " (SELECT COUNT(*) FROM baoming b WHERE b.huodong_id = h.id"
            " AND b.zhuang_tai = '通过') AS canhui_count"
            " FROM huodong h LEFT JOIN fenlei f ON h.fenlei_id = f.id"
            " WHERE h.zhuang_tai IN ('已发布', '进行中')"
            " ORDER BY h.kaishi_shijian DESC LIMIT ? OFFSET ?",
            (da_xiao, (ye - 1) * da_xiao),
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def find_public(huodong_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT h.*, f.ming_cheng AS fenlei_ming_cheng"
            " FROM huodong h LEFT JOIN fenlei f ON h.fenlei_id = f.id"
            " WHERE h.id = ? AND h.zhuang_tai IN ('已发布', '进行中')",
            (huodong_id,),
        ).fetchone()
    finally:
        conn.close()


def count_by_status():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT zhuang_tai, COUNT(*) AS cnt FROM huodong"
            " GROUP BY zhuang_tai"
        ).fetchall()
        return {r["zhuang_tai"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def count_baoming_by_status():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT zhuang_tai, COUNT(*) AS cnt FROM baoming"
            " GROUP BY zhuang_tai"
        ).fetchall()
        return {r["zhuang_tai"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def export_rows():
    # 台账报表用：全量活动带分类与报名统计
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT h.id, h.ming_cheng, h.kaishi_shijian,"
            " h.jieshu_shijian, h.di_zhi, h.bao_ming_shang_xian,"
            " h.zhuang_tai, f.ming_cheng AS fenlei_ming_cheng,"
            " (SELECT COUNT(*) FROM baoming b WHERE b.huodong_id = h.id)"
            " AS bao_ming_count"
            " FROM huodong h LEFT JOIN fenlei f ON h.fenlei_id = f.id"
            " ORDER BY h.kaishi_shijian DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def find_by_name(name):
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM huodong WHERE ming_cheng = ?",
            (name,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_published():
    # 活动大厅角标：已发布+进行中的场次
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM huodong"
            " WHERE zhuang_tai IN ('已发布', '进行中')"
        ).fetchone()[0]
    finally:
        conn.close()


def count_by_fenlei():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT fenlei_id, COUNT(*) AS cnt FROM huodong"
            " GROUP BY fenlei_id"
        ).fetchall()
        return {r["fenlei_id"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def find_by_ids(ids):
    if not ids:
        return []
    marks = ",".join("?" * len(ids))
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM huodong WHERE id IN (%s)" % marks,
            list(ids),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
