from app.common.helpers import check_page


def build(filters, base_table, alias=""):
    # 多条件检索构建：检索页和导出共用一套条件
    # filters 里空值自动跳过，值里带 % 当模糊匹配
    where = " WHERE 1=1"
    params = []
    prefix = alias + "." if alias else ""
    for col, value in filters.items():
        if value is None or value == "" or value == 0:
            continue
        if isinstance(value, str) and "%" in value:
            where += " AND %s%s LIKE ?" % (prefix, col)
            params.append(value)
        else:
            where += " AND %s%s = ?" % (prefix, col)
            params.append(value)
    return where, params


def page_sql(base, where, params, ye, da_xiao, order=""):
    # base 形如 "SELECT ... FROM x"，拼上条件与分页
    ye, da_xiao = check_page(ye, da_xiao)
    sql = base + where + order + " LIMIT ? OFFSET ?"
    return sql, params + [da_xiao, (ye - 1) * da_xiao]


def empty_hint(key):
    from app.common.constants import EMPTY_TIPS
    return EMPTY_TIPS.get(key, "暂时没有数据")
