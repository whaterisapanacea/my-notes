from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from app.common.auth import require_roles
from app.services import baobiao_service, baoming_service, canhui_service

router = APIRouter(prefix="/baobiao")


def _stream(data, filename):
    import io
    return StreamingResponse(io.BytesIO(data),
                             media_type="application/vnd.openxmlformats"
                             "-officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition":
                                      "attachment; filename=%s" % filename})


@router.get("/export-baoming")
def export_baoming(request: Request, huodong_id: int = 0, zhuang_tai="",
                   start="", end=""):
    require_roles("管理员", "审核员")(request)
    rows = baoming_service.export_rows(huodong_id, zhuang_tai, start, end)
    data = baobiao_service.export_baoming(rows)
    return _stream(data, "report.xlsx")


@router.get("/export-canhui")
def export_canhui(request: Request, huodong_id: int = 0):
    require_roles("管理员", "审核员")(request)
    from app.dao import canhui_dao
    rows = canhui_dao.export_rows(huodong_id)
    data = baobiao_service.export_canhui(rows)
    return _stream(data, "report.xlsx")


@router.get("/export-summary")
def export_summary(request: Request, start="", end=""):
    require_roles("管理员", "审核员")(request)
    data = baobiao_service.export_huodong_summary(start, end)
    return _stream(data, "report.xlsx")
