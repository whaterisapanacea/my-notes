# -*- coding: utf-8 -*-
"""会话清理：退出登录的失效 token 定期清掉，避免会话表越积越多。"""
from app import dao
from app.common import now_str, xiao_xi


def qing_li_shi_xiao_hui_yuan(conn):
    """把所有已失效的会话清掉，只留还在用的。"""
    n = conn.execute(
        "SELECT COUNT(*) AS n FROM denglu_session WHERE shi_xiao = 0"
    ).fetchone()["n"]
    conn.execute("DELETE FROM denglu_session WHERE shi_xiao = 0")
    conn.commit()
    return xiao_xi(
        ok=True,
        msg="已清理 " + str(n) + " 条失效会话",
        data={"qing_li_shu": n},
    )


def hui_yuan_shu(conn):
    """当前在线的管理员数，首页右上角显示。"""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM denglu_session WHERE shi_xiao = 1"
    ).fetchone()
    return xiao_xi(ok=True, data={"zai_xian_shu": row["n"]})
