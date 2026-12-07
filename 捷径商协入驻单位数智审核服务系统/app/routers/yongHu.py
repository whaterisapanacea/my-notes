"""账号管理路由：/yongHu/*、/jiaoSe/list。"""

from fastapi import APIRouter, Depends, HTTPException

from app.common.pagination import norm_page
from app.deps import get_current_user
from app.services import yongHu_service

router = APIRouter(tags=["yongHu"])


def _biz(e):
    raise HTTPException(status_code=400, detail=e.msg)


@router.get("/yongHu/list")
def lie(user: dict = Depends(get_current_user), account: str = "",
        xingMing: str = "", jiaoSe: str = "", zhuangTai: str = "",
        ye: int = 1, daXiao: int = 10):
    ye, da_xiao = norm_page(ye, daXiao)
    params = {"account": account, "xingMing": xingMing,
              "jiaoSe": jiaoSe, "zhuangTai": zhuangTai, "ye": ye,
              "daXiao": da_xiao}
    return yongHu_service.lie_yongHu(params)


@router.get("/jiaoSe/list")
def lieJiaoSe(user: dict = Depends(get_current_user)):
    return yongHu_service.lie_jiaoSe()


@router.post("/yongHu/add")
def tianJia(form: dict, user: dict = Depends(get_current_user)):
    try:
        return yongHu_service.add_yongHu(user, form or {})
    except yongHu_service.BizError as e:
        _biz(e)


@router.post("/yongHu/update")
def gai(form: dict, user: dict = Depends(get_current_user)):
    try:
        return yongHu_service.gai_yongHu(user, int(form.get("id", 0)),
                                         form or {})
    except yongHu_service.BizError as e:
        _biz(e)


@router.post("/yongHu/miMaChongZhi")
def miMaChongZhi(form: dict, user: dict = Depends(get_current_user)):
    try:
        return yongHu_service.chong_zhi_miMa(
            user, int(form.get("id", 0)), form.get("newMiMa", ""))
    except yongHu_service.BizError as e:
        _biz(e)


@router.post("/yongHu/delete")
def shanChu(form: dict, user: dict = Depends(get_current_user)):
    try:
        return yongHu_service.shan_yongHu(user, int(form.get("id", 0)))
    except yongHu_service.BizError as e:
        _biz(e)
