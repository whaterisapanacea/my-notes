# -*- coding: utf-8 -*-
"""登录相关的数据访问。"""
from app.common import now_str, shengcheng_token


def chao_xun_yong_hu(conn, username, mi_ma):
    """按账号密码查管理员，密码在库里存的是 sha256。"""
    row = conn.execute(
        "SELECT id, username, xing_ming FROM denglu_yong_hu"
        " WHERE username = ? AND mi_ma = ?",
        (username, mi_ma),
    ).fetchone()
    return dict(row) if row else None


def chuang_jian_hui_yuan(conn, yong_hu_id):
    """登录成功后发一个 token 存库，之后请求都带它。"""
    token = shengcheng_token()
    conn.execute(
        "INSERT INTO denglu_session (token, yong_hu_id, chuang_jian_shijian, shi_xiao)"
        " VALUES (?, ?, ?, 1)",
        (token, yong_hu_id, now_str()),
    )
    conn.commit()
    return token


def chao_xun_yong_hu_ci(conn, token):
    """按 token 查当前管理员，查不到说明没登录或会话过期。"""
    row = conn.execute(
        "SELECT y.id, y.username, y.xing_ming FROM denglu_yong_hu y"
        " JOIN denglu_session s ON s.yong_hu_id = y.id"
        " WHERE s.token = ? AND s.shi_xiao = 1",
        (token,),
    ).fetchone()
    return dict(row) if row else None


def tiao_chu_hui_yuan(conn, token):
    """退出登录：把对应会话标记失效，不物理删除，方便以后排查。"""
    conn.execute("UPDATE denglu_session SET shi_xiao = 0 WHERE token = ?", (token,))
    conn.commit()


def bao_ming_hui_yuan_shu(conn):
    """首页上显示的累计报名数。"""
    row = conn.execute("SELECT COUNT(*) AS n FROM bao_ming").fetchone()
    return row["n"]
