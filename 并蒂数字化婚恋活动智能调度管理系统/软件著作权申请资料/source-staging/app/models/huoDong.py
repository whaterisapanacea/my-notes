# -*- coding: utf-8 -*-
"""线下相亲活动的请求模型。"""
from pydantic import BaseModel


class HuoDongIn(BaseModel):
    """新增或编辑线下活动时提交的字段。"""

    ming_cheng: str
    lei_xing: str
    di_zhi: str
    kaishi_shijian: str
    jieshu_shijian: str
    ren_shang_xian_e: int
    fei_yong: float = 0
    shuo_ming: str = ""
    zhuang_tai: str = "daishenqing"
