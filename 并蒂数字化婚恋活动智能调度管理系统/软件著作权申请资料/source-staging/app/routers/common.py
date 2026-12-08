# -*- coding: utf-8 -*-
"""给前端下拉框用的字典与选项接口。"""
from fastapi import APIRouter, Depends, Request

from app.common import xiao_xi, yao_qiu_denglu

router = APIRouter(prefix="/common", dependencies=[Depends(yao_qiu_denglu)])


@router.get("/options")
async def options(request: Request):
    """各业务字典：活动类型、专场状态、审核状态、性别、分组类型等。"""
    return xiao_xi(ok=True, data={
        "huo_dong_lei_xing": [
            {"value": "huwai tuozhan", "label": "户外拓展"},
            {"value": "zhuoyou ju", "label": "桌游局"},
            {"value": "dushuhui", "label": "读书会"},
            {"value": "guanyinghui", "label": "观影会"},
            {"value": "chahuahui", "label": "茶话会"},
        ],
        "zhuan_chang_zhuang_tai": [
            {"value": "weikaishi", "label": "未开始"},
            {"value": "baoming", "label": "报名中"},
            {"value": "jinxingzhong", "label": "进行中"},
            {"value": "yijieshu", "label": "已结束"},
        ],
        "huo_dong_zhuang_tai": [
            {"value": "daishenqing", "label": "待审核"},
            {"value": "baoming", "label": "报名中"},
            {"value": "jinxingzhong", "label": "进行中"},
            {"value": "yijieshu", "label": "已结束"},
        ],
        "shen_he": [
            {"value": "daishenhe", "label": "待审核"},
            {"value": "tongguo", "label": "已通过"},
            {"value": "jujue", "label": "已拒绝"},
        ],
        "xing_bie": [
            {"value": "nan", "label": "男"},
            {"value": "nv", "label": "女"},
        ],
        "pai_qi_lei_xing": [
            {"value": "chu_shi_jian_mian", "label": "初识见面"},
            {"value": "cha_hua_hu_dong", "label": "茶话互动"},
            {"value": "zi_you_jiao_liu", "label": "自由交流"},
        ],
        "pai_qi_zhuang_tai": [
            {"value": "paipanZhong", "label": "排期中"},
            {"value": "paipanWancheng", "label": "已排定"},
            {"value": "yiJieChu", "label": "已结束"},
        ],
        "fang_shi": [
            {"value": "saoma", "label": "扫码签到"},
            {"value": "shou_dong", "label": "手动登记"},
        ],
        "fen_zu_lei_xing": [
            {"value": "an_nian_dao", "label": "按年龄"},
            {"value": "an_xing_qu", "label": "按兴趣"},
        ],
    })
