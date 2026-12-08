# -*- coding: utf-8 -*-
"""人员分组的请求模型。"""
from pydantic import BaseModel


class FenZuIn(BaseModel):
    """新增或编辑分组时提交的字段。"""

    ming_cheng: str
    shu_ying_id: int
    shu_ying_lei_xing: str
    lei_xing: str
    zu_zhang: str = ""
    rong_e: int = 0


class FenZuMemberIn(BaseModel):
    """往组里加人或移人时提交的参数。"""

    id: int
    bao_ming_ids: list
