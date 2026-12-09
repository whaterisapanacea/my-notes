from app.common.helpers import check_page


def build_where(filters):
    # 通用查询条件构建：传进来的是 {列名: 值}，空值自动跳过
    where = " WHERE 1=1"
    params = []
    for col, value in filters.items():
        if value is None or value == "" or value == 0:
            continue
        if isinstance(value, str) and "%" in value:
            where += " AND %s LIKE ?" % col
            params.append(value)
        else:
            where += " AND %s = ?" % col
            params.append(value)
    return where, params


def paginate(conn, base_sql, where, params, ye, da_xiao, order=""):
    # base_sql 里用 {where} 占位，order 单独拼，防注入
    total = conn.execute(
        "SELECT COUNT(*) FROM (" + base_sql + ")" + where, params
    ).fetchone()[0]
    sql = base_sql + where + order + " LIMIT ? OFFSET ?"
    rows = conn.execute(sql, params + [da_xiao, (ye - 1) * da_xiao]).fetchall()
    return {"total": total, "rows": rows}


def page_args(ye, da_xiao):
    return check_page(ye, da_xiao)
