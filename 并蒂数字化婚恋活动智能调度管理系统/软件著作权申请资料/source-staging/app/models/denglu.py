# -*- coding: utf-8 -*-
"""登录相关的请求模型。"""
from pydantic import BaseModel


class DengLuIn(BaseModel):
    """登录页提交的账号密码。"""

    username: str
    mi_ma: str
