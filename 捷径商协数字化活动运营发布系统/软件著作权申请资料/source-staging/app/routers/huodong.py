from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from app.common.auth import require_roles
from app.models import HuodongIn, HuodongStatusIn
from app.services import huodong_service

router = APIRouter(prefix="/huodong")


@router.get("/list")
def list_huodong(request: Request, ming_cheng="", fenlei_id: int = 0,
                zhuang_tai="", start="", end="", ye: int = 1, da_xiao: int = 10):
    require_roles("管理员", "审核员")(request)
    return huodong_service.list_page(ming_cheng, fenlei_id, zhuang_tai,
                                     start, end, ye, da_xiao)


@router.get("/detail")
def detail_huodong(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    return huodong_service.get(id)


@router.post("/add")
def add_huodong(request: Request, data: HuodongIn):
    require_roles("管理员")(request)
    huodong_id = huodong_service.add(data)
    return {"ok": True, "msg": "活动已保存为草稿", "id": huodong_id}


@router.post("/update")
def update_huodong(request: Request, data: HuodongIn):
    require_roles("管理员")(request)
    huodong_id = int(request.query_params.get("id", 0))
    huodong_service.update(huodong_id, data)
    return {"ok": True, "msg": "活动已更新"}


@router.post("/delete")
def delete_huodong(request: Request):
    require_roles("管理员")(request)
    huodong_id = int(request.query_params.get("id", 0))
    huodong_service.delete(huodong_id)
    return {"ok": True, "msg": "活动已删除"}


@router.post("/status")
def change_status(request: Request, data: HuodongStatusIn):
    require_roles("管理员")(request)
    huodong_id = int(request.query_params.get("id", 0))
    huodong_service.change_status(huodong_id, data.zhuang_tai)
    return {"ok": True, "msg": "活动状态已更新"}


@router.get("/status-options")
def status_options(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    row = huodong_service.get(id)
    return huodong_service.status_options(row["zhuang_tai"])


@router.get("/export")
def export_huodong(request: Request):
    require_roles("管理员", "审核员")(request)
    rows = huodong_service.export_rows()
    from app.services import baobiao_service
    data = baobiao_service.export_huodong_list(rows)
    import io
    return StreamingResponse(io.BytesIO(data),
                             media_type="application/vnd.openxmlformats-"
                             "officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition":
                                      "attachment; filename=report.xlsx"})


@router.get("/public")
def public_list(request: Request, ye: int = 1, da_xiao: int = 20):
    return huodong_service.public_list(ye, da_xiao)


@router.get("/public-detail")
def public_detail(request: Request, id: int = 0):
    return huodong_service.public_detail(id)
