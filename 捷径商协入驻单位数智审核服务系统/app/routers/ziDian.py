"""字典路由：/ziDian/hangYe/*、/ziDian/diFang/*。"""

from fastapi import APIRouter, Depends, HTTPException

from app.deps import get_current_user
from app.services import ziDian_service

router = APIRouter(prefix="/ziDian", tags=["ziDian"])


def _biz(e):
    raise HTTPException(status_code=400, detail=e.msg)


@router.get("/hangYe/list")
def lieHangYe(user: dict = Depends(get_current_user)):
    return ziDian_service.lie_hangYe()


@router.post("/hangYe/add")
def tianHangYe(form: dict, user: dict = Depends(get_current_user)):
    try:
        return ziDian_service.tian_hangYe(user, form or {})
    except ziDian_service.BizError as e:
        _biz(e)


@router.post("/hangYe/update")
def gaiHangYe(form: dict, user: dict = Depends(get_current_user)):
    try:
        return ziDian_service.gai_hangYe(user, int(form.get("id", 0)),
                                          form or {})
    except ziDian_service.BizError as e:
        _biz(e)


@router.post("/hangYe/delete")
def shanHangYe(form: dict, user: dict = Depends(get_current_user)):
    try:
        return ziDian_service.shan_hangYe(user, int(form.get("id", 0)))
    except ziDian_service.BizError as e:
        _biz(e)


@router.post("/hangYe/xuHao")
def gaiXuHao(form: dict, user: dict = Depends(get_current_user)):
    try:
        return ziDian_service.gai_xuHao(user, int(form.get("id", 0)),
                                       int(form.get("xuHao", 99)))
    except ziDian_service.BizError as e:
        _biz(e)


@router.get("/diFang/list")
def lieDiFang(user: dict = Depends(get_current_user)):
    return ziDian_service.lie_diFang()


@router.post("/diFang/add")
def tianDiFang(form: dict, user: dict = Depends(get_current_user)):
    try:
        return ziDian_service.tian_diFang(user, form or {})
    except ziDian_service.BizError as e:
        _biz(e)


@router.post("/diFang/update")
def gaiDiFang(form: dict, user: dict = Depends(get_current_user)):
    try:
        return ziDian_service.gai_diFang(user, int(form.get("id", 0)),
                                          form or {})
    except ziDian_service.BizError as e:
        _biz(e)


@router.post("/diFang/xuHao")
def gaiDiFangXuHao(form: dict, user: dict = Depends(get_current_user)):
    try:
        return ziDian_service.gai_diFang_xuHao(
            user, int(form.get("id", 0)), int(form.get("xuHao", 99)))
    except ziDian_service.BizError as e:
        _biz(e)


@router.post("/diFang/delete")
def shanDiFang(form: dict, user: dict = Depends(get_current_user)):
    try:
        return ziDian_service.shan_diFang(user, int(form.get("id", 0)))
    except ziDian_service.BizError as e:
        _biz(e)
