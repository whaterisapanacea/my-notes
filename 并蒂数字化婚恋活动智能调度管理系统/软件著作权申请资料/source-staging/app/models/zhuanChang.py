# -*- coding: utf-8 -*-
"""线上相亲专场的请求模型。"""
from pydantic import BaseModel


class ZhuanChangIn(BaseModel):
    """新增或编辑专场时提交的字段。"""

    ming_cheng: str
    zhu_ti: str
    bao_ming_jiezhi_shijian: str
    huo_dong_kaishi_shijian: str
    ren_shang_xian_e: int
    jian_jie: str = ""
    zhuang_tai: str = "weikaishi"
