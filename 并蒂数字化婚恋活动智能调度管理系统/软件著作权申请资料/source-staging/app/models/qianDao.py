# -*- coding: utf-8 -*-
"""签到管理的请求模型。"""
from typing import Optional

from pydantic import BaseModel


class QianDaoIn(BaseModel):
    """新增或编辑签到记录时提交的字段。"""

    bao_ming_id: int
    huo_dong_id: Optional[int] = None
    zhuan_chao_id: Optional[int] = None
    pai_qi_id: Optional[int] = None
    qian_dao_shijian: str
    fang_shi: str = "shou_dong"
    zhuang_tai: str = "yi_qiandao"
