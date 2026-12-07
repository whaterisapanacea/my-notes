"""单位档案路由：/dangAn/*。"""

from fastapi import APIRouter, Depends, HTTPException

from app.common.pagination import norm_page
from app.deps import get_current_user
from app.services import dangAn_service

router = APIRouter(prefix="/dangAn", tags=["dangAn"])


def _biz(e):
    raise HTTPException(status_code=400, detail=e.msg)


@router.get("/list")
def lie(user: dict = Depends(get_current_user), mingCheng: str = "",
        daima: str = "", leixing: str = "", hangYe: str = "",
        diFang: str = "", zhuangTai: str = "", kaishi: str = "",
        jieshu: str = "", ye: int = 1, daXiao: int = 10):
    ye, da_xiao = norm_page(ye, daXiao)
    params = {"mingCheng": mingCheng, "daima": daima, "leixing": leixing,
              "hangYe": hangYe, "diFang": diFang, "zhuangTai": zhuangTai,
              "kaishi": kaishi, "jieshu": jieshu, "ye": ye,
              "daXiao": da_xiao}
    return dangAn_service.query_list(user, params)


@router.get("/xinXi")
def xinXi(id: int, user: dict = Depends(get_current_user)):
    try:
        return dangAn_service.xin_xi(user, id)
    except dangAn_service.BizError as e:
        _biz(e)


@router.post("/add")
def xinJia(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dangAn_service.xin_jia(user, form or {})
    except dangAn_service.BizError as e:
        _biz(e)


@router.post("/update")
def gai(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dangAn_service.gai_dangAn(user, int(form.get("id", 0)),
                                         form or {})
    except dangAn_service.BizError as e:
        _biz(e)


@router.post("/tingYong")
def tingYong(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dangAn_service.ting_yong(user, int(form.get("id", 0)))
    except dangAn_service.BizError as e:
        _biz(e)


@router.post("/huifu")
def huifu(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dangAn_service.hui_fu(user, int(form.get("id", 0)))
    except dangAn_service.BizError as e:
        _biz(e)


@router.post("/delete")
def shanChu(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dangAn_service.shan_chu(user, int(form.get("id", 0)))
    except dangAn_service.BizError as e:
        _biz(e)
