"""信息变更路由：/bianGeng/*。"""

from fastapi import APIRouter, Depends, HTTPException

from app.common.pagination import norm_page
from app.deps import get_current_user
from app.services import bianGeng_service

router = APIRouter(prefix="/bianGeng", tags=["bianGeng"])


def _biz(e):
    raise HTTPException(status_code=400, detail=e.msg)


@router.get("/list")
def lie(user: dict = Depends(get_current_user), mingCheng: str = "",
        zhuangTai: str = "", dangAnId: int = 0, ye: int = 1,
        daXiao: int = 10):
    ye, da_xiao = norm_page(ye, daXiao)
    params = {"mingCheng": mingCheng, "zhuangTai": zhuangTai,
              "dangAnId": dangAnId, "ye": ye, "daXiao": da_xiao}
    return bianGeng_service.query_list(user, params)


@router.get("/xinXi")
def xinXi(id: int, user: dict = Depends(get_current_user)):
    try:
        return bianGeng_service.xin_xi(user, id)
    except bianGeng_service.BizError as e:
        _biz(e)


@router.get("/ziDuan")
def lieZiDuan(user: dict = Depends(get_current_user)):
    """可发起变更的字段清单，前端下拉用。"""
    return {"list": [
        {"value": k, "label": v}
        for k, v in bianGeng_service.BIANGENG_FIELDS.items()
    ]}


@router.post("/add")
def qiYing(form: dict, user: dict = Depends(get_current_user)):
    try:
        return bianGeng_service.qi_ying(user, int(form.get("dangAnId", 0)),
                                        form.get("ziDuan", ""),
                                        form.get("xinZhi", ""),
                                        form.get("bianGengYuanYin", ""))
    except bianGeng_service.BizError as e:
        _biz(e)


@router.post("/shenHe")
def shenHe(form: dict, user: dict = Depends(get_current_user)):
    try:
        return bianGeng_service.shen_he(user, int(form.get("id", 0)),
                                        form.get("jieGuo", ""),
                                        form.get("yiJian", ""))
    except bianGeng_service.BizError as e:
        _biz(e)
