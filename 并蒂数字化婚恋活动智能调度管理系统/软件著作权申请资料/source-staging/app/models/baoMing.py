# -*- coding: utf-8 -*-
"""报名管理的请求模型。"""
from typing import Optional

from pydantic import BaseModel


class BaoMingIn(BaseModel):
    """新增或编辑报名记录时提交的字段。"""

    xing_ming: str
    xing_bie: str
    nian_ling: int
    dian_hua: str
    zhi_ye: str = ""
    cheng_shi: str = ""
    yao_qiu: str = ""
    zhuan_chao_id: Optional[int] = None
    huo_dong_id: Optional[int] = None
    pai_qi_id: int = None
    shen_he: str = "daishenhe"


class ShenHeIn(BaseModel):
    """审核时提交的参数：报名 id 与审核结果。"""

    id: int
    shen_he: str
