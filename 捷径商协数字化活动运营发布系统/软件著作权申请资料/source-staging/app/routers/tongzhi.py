from fastapi import APIRouter, Request

from app.common.auth import require_roles
from app.models import TongzhiIn
from app.services import tongzhi_service

router = APIRouter(prefix="/tongzhi")


@router.get("/list")
def list_tongzhi(request: Request, biao_ti="", ye: int = 1, da_xiao: int = 10):
    require_roles("管理员", "审核员")(request)
    return tongzhi_service.list_page(biao_ti, ye, da_xiao)


@router.post("/preview")
def preview_tongzhi(request: Request, data: TongzhiIn):
    require_roles("管理员", "审核员")(request)
    count = tongzhi_service.preview_target(data)
    return {"ok": True, "target_count": count}


@router.post("/add")
def add_tongzhi(request: Request, data: TongzhiIn):
    user = require_roles("管理员", "审核员")(request)
    tongzhi_id, target_count = tongzhi_service.add(data, user["ming_cheng"])
    return {"ok": True, "msg": "通知已推送", "id": tongzhi_id,
            "target_count": target_count}


@router.post("/void")
def void_tongzhi(request: Request):
    require_roles("管理员", "审核员")(request)
    tongzhi_id = int(request.query_params.get("id", 0))
    result = tongzhi_service.void(tongzhi_id)
    return {"ok": True, "msg": result["msg"]}
