from app.db import get_conn


def build_where(huodong_id=0, xing_ming="", dan_wei="",
                shou_ji="", zhuang_tai="", start="", end=""):
    where = " WHERE 1=1"
    params = []
    if huodong_id:
        where += " AND b.huodong_id = ?"
        params.append(huodong_id)
    if xing_ming:
        where += " AND b.xing_ming LIKE ?"
        params.append("%" + xing_ming + "%")
    if dan_wei:
        where += " AND b.dan_wei LIKE ?"
        params.append("%" + dan_wei + "%")
    if shou_ji:
        where += " AND b.shou_ji_phone LIKE ?"
        params.append("%" + shou_ji + "%")
    if zhuang_tai:
        where += " AND b.zhuang_tai = ?"
        params.append(zhuang_tai)
    if start:
        where += " AND b.ti_jiao_shijian >= ?"
        params.append(start)
    if end:
        where += " AND b.ti_jiao_shijian <= ?"
        params.append(end + " 23:59")
    return where, params


def list_page(huodong_id=0, xing_ming="", dan_wei="", shou_ji="",
              zhuang_tai="", start="", end="", ye=1, da_xiao=10):
    where, params = build_where(huodong_id, xing_ming, dan_wei,
                                shou_ji, zhuang_tai, start, end)
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM baoming b" + where, params
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT b.*, h.ming_cheng AS huodong_ming_cheng"
            " FROM baoming b LEFT JOIN huodong h ON b.huodong_id = h.id" +
            where + " ORDER BY b.ti_jiao_shijian DESC LIMIT ? OFFSET ?",
            params + [da_xiao, (ye - 1) * da_xiao],
        ).fetchall()
        return {"total": total, "rows": [dict(r) for r in rows]}
    finally:
        conn.close()


def find_by_id(baoming_id):
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT b.*, h.ming_cheng AS huodong_ming_cheng"
            " FROM baoming b LEFT JOIN huodong h ON b.huodong_id = h.id"
            " WHERE b.id = ?",
            (baoming_id,),
        ).fetchone()
    finally:
        conn.close()


def find_by_phone(huodong_id, phone):
    # 同一活动同手机号只收一次有效报名，重复提交直接拦下
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM baoming WHERE huodong_id = ?"
            " AND shou_ji_phone = ? AND zhuang_tai != '作废'",
            (huodong_id, phone),
        ).fetchone()
    finally:
        conn.close()


def find_rejected(huodong_id, phone):
    # 被驳回的历史记录，重报时展示上次的驳回理由
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT * FROM baoming WHERE huodong_id = ?"
            " AND shou_ji_phone = ? AND zhuang_tai = '驳回'"
            " ORDER BY id DESC LIMIT 1",
            (huodong_id, phone),
        ).fetchone()
    finally:
        conn.close()


def submit(huodong_id, xing_ming, dan_wei, phone, email,
           zi_ding_yi, now_str):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO baoming (huodong_id, xing_ming, dan_wei,"
            " shou_ji_phone, you_xiang, zhuang_tai, ti_jiao_shijian,"
            " zi_ding_yi) VALUES (?, ?, ?, ?, ?, '待审核', ?, ?)",
            (huodong_id, xing_ming, dan_wei, phone, email,
             now_str, zi_ding_yi),
        )
        conn.commit()
        return conn.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]
    finally:
        conn.close()


def audit(baoming_id, result, yi_jian, shen_he_ren, now_str):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE baoming SET zhuang_tai = ?, shen_he_yi_jian = ?,"
            " shen_he_ren = ?, shen_he_shijian = ? WHERE id = ?",
            (result, yi_jian, shen_he_ren, now_str, baoming_id),
        )
        conn.commit()
    finally:
        conn.close()


def void(baoming_id):
    conn = get_conn()
    try:
        conn.execute(
            "UPDATE baoming SET zhuang_tai = '作废' WHERE id = ?",
            (baoming_id,),
        )
        conn.commit()
    finally:
        conn.close()


def count_by_huodong(huodong_id):
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT zhuang_tai, COUNT(*) AS cnt FROM baoming"
            " WHERE huodong_id = ? GROUP BY zhuang_tai",
            (huodong_id,),
        ).fetchall()
        return {r["zhuang_tai"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def count_by_status():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT zhuang_tai, COUNT(*) AS cnt FROM baoming"
            " GROUP BY zhuang_tai"
        ).fetchall()
        return {r["zhuang_tai"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def export_rows(huodong_id=0, zhuang_tai="", start="", end=""):
    where, params = build_where(huodong_id, "", "", "",
                                zhuang_tai, start, end)
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT b.id, h.ming_cheng AS huodong_ming_cheng,"
            " b.xing_ming, b.dan_wei, b.shou_ji_phone, b.you_xiang,"
            " b.zhuang_tai, b.shen_he_ren, b.shen_he_shijian,"
            " b.ti_jiao_shijian"
            " FROM baoming b LEFT JOIN huodong h ON b.huodong_id = h.id" +
            where + " ORDER BY b.ti_jiao_shijian DESC",
            params,
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def recent(ye=1, da_xiao=10):
    # 最近提交的报名，审核页待办角标用
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT b.id, b.huodong_id, h.ming_cheng AS"
            " huodong_ming_cheng, b.xing_ming, b.dan_wei,"
            " b.shou_ji_phone, b.zhuang_tai, b.ti_jiao_shijian"
            " FROM baoming b LEFT JOIN huodong h ON b.huodong_id = h.id"
            " WHERE b.zhuang_tai = '待审核'"
            " ORDER BY b.ti_jiao_shijian DESC LIMIT ? OFFSET ?",
            (da_xiao, (ye - 1) * da_xiao),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_today():
    # 今日新增报名数，看板"今日"卡片用
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM baoming"
            " WHERE ti_jiao_shijian >= date('now','localtime')"
        ).fetchone()[0]
    finally:
        conn.close()


def count_week():
    # 近7天报名数
    conn = get_conn()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM baoming"
            " WHERE ti_jiao_shijian >="
            " datetime('now','localtime','-7 days')"
        ).fetchone()[0]
    finally:
        conn.close()


def find_by_phone_any(phone):
    # 全库查手机号：检索页按手机号反查这个人报过哪些活动
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT b.*, h.ming_cheng AS huodong_ming_cheng"
            " FROM baoming b LEFT JOIN huodong h ON b.huodong_id = h.id"
            " WHERE b.shou_ji_phone = ?"
            " ORDER BY b.ti_jiao_shijian DESC",
            (phone,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def export_by_phone(phone):
    # 按手机号导出个人报名历史，单位核对用
    return find_by_phone_any(phone)
