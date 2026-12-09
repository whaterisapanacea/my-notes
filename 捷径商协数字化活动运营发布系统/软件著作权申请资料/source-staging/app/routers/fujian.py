from fastapi import APIRouter, File, Request, UploadFile

from app.common.auth import require_roles
from app.services import fujian_service, tongji_service

router = APIRouter(prefix="/fujian")


@router.get("/export")
def export_fujian(request: Request, huodong_id: int = 0):
    require_roles("管理员", "审核员")(request)
    from app.services import baobiao_service
    from fastapi.responses import StreamingResponse
    import io
    rows = fujian_service.list_page(huodong_id, "", ye=1, da_xiao=500)["rows"]
    data = baobiao_service.export_fujian(rows)
    return StreamingResponse(io.BytesIO(data),
                             media_type="application/vnd.openxmlformats-"
                             "officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition":
                                      "attachment; filename=report.xlsx"})


@router.get("/recent")
def recent_fujian(request: Request, ye: int = 1, da_xiao: int = 10):
    require_roles("管理员", "审核员")(request)
    return fujian_service.recent(ye, da_xiao)


@router.get("/stats")
def stats_fujian(request: Request):
    require_roles("管理员", "审核员")(request)
    return fujian_service.stats()


@router.get("/list")
def list_fujian(request: Request, huodong_id: int = 0, wen_jian_ming="",
               ye: int = 1, da_xiao: int = 50):
    require_roles("管理员", "审核员")(request)
    return fujian_service.list_page(huodong_id, wen_jian_ming,
                                    ye, da_xiao)


@router.post("/upload")
async def upload_fujian(request: Request, file: UploadFile):
    user = require_roles("管理员", "审核员")(request)
    huodong_id = int(request.query_params.get("id", 0))
    fujian_id = fujian_service.upload(huodong_id, file, user["ming_cheng"])
    return {"ok": True, "msg": "附件已上传", "id": fujian_id}


@router.post("/delete")
def delete_fujian(request: Request):
    require_roles("管理员", "审核员")(request)
    fujian_id = int(request.query_params.get("id", 0))
    fujian_service.delete(fujian_id)
    return {"ok": True, "msg": "附件已删除"}


@router.get("/download")
def download_fujian(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    row, path = fujian_service.get_path(id)
    from fastapi.responses import FileResponse
    return FileResponse(str(path), filename="report.txt")
