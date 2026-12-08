# -*- coding: utf-8 -*-
"""审核工作量的业务组装。"""
from app import dao
from app.common import xiao_xi


def shen_he_ren_wu(conn, kai_shi="", jie_shu=""):
    rows = dao.shenHeRenWu.shen_he_ren_wu(conn, kai_shi, jie_shu)
    return xiao_xi(ok=True, data={"lie_biao": rows})
