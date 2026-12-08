# -*- coding: utf-8 -*-
"""数据汇总的时间区间参数，统计接口共用。"""
from pydantic import BaseModel


class ShiJianQuJian(BaseModel):
    """按月份拉报表时用的起止时间。"""

    kai_shi: str = ""
    jie_shu: str = ""
