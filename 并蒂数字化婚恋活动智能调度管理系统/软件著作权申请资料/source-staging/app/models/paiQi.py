# -*- coding: utf-8 -*-
"""场次排期的请求模型。"""
from typing import Optional

from pydantic import BaseModel


class PaiQiIn(BaseModel):
    """新增或编辑场次时提交的字段。"""

    huo_dong_id: int
    zhu_ti: str
    kaishi_shijian: str
    jieshu_shijian: str
    lei_xing: str
    chang_di: str
    zhu_ren: str = ""
    rong_e: int
    zhuang_tai: str = "paipanZhong"


class ChongTuIn(BaseModel):
    """冲突检测时提交的参数，用于新增或编辑前先问一句。"""

    huo_dong_id: int
    chang_di: str
    kaishi_shijian: str
    jieshu_shijian: str
    pai_qi_id: Optional[int] = None
