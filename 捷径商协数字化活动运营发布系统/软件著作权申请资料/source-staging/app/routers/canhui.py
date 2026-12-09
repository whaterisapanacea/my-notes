from fastapi import APIRouter, Request

from app.common.auth import require_roles
from app.models import BatchSignInIn, QiandaoIn
from app.services import canhui_service

router = APIRouter(prefix="/canhui")


@router.get("/list")
def list_canhui(request: Request, huodong_id: int = 0, xing_ming="",
                dan_wei="", qian_dao="", ye: int = 1, da_xiao: int = 15):
    require_roles("管理员", "审核员")(request)
    return canhui_service.list_page(huodong_id, xing_ming, dan_wei,
                                   qian_dao, ye, da_xiao)


@router.get("/detail")
def detail_canhui(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    from app.dao import canhui_dao
    row = canhui_dao.find_by_id(id)
    if not row:
        from app.common.helpers import not_found
        not_found("台账记录不存在")
    return row


@router.get("/export")
def export_canhui(request: Request, huodong_id: int = 0):
    require_roles("管理员", "审核员")(request)
    from app.dao import canhui_dao
    from app.services import baobiao_service
    from fastapi.responses import StreamingResponse
    import io
    rows = canhui_dao.export_rows(huodong_id)
    data = baobiao_service.export_canhui(rows)
    return StreamingResponse(io.BytesIO(data),
                             media_type="application/vnd.openxmlformats-"
                             "officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition":
                                      "attachment; filename=report.xlsx"})


@router.get("/summary")
def summary_canhui(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    return canhui_service.summary(id)


@router.post("/signin")
def signin_canhui(request: Request, data: QiandaoIn):
    user = require_roles("管理员", "审核员")(request)
    huodong_id = int(request.query_params.get("id", 0))
    result = canhui_service.signin(huodong_id, data.shou_ji_phone,
                                   user["ming_cheng"])
    return {"ok": True, "msg": result["msg"]}


@router.post("/batch-signin")
def batch_signin(request: Request, data: BatchSignInIn):
    user = require_roles("管理员", "审核员")(request)
    huodong_id = int(request.query_params.get("id", 0))
    result = canhui_service.batch_signin(huodong_id, data.phones,
                                        user["ming_cheng"])
    return {"ok": True, "msg": "批量签到完成",
            "ok_count": result["ok"],
            "miss": result["miss"], "dup": result["dup"]}


@router.post("/unsignin")
def unsignin_canhui(request: Request):
    require_roles("管理员", "审核员")(request)
    canhui_id = int(request.query_params.get("id", 0))
    result = canhui_service.unsignin(canhui_id)
    return {"ok": True, "msg": result["msg"]}


@router.post("/void")
def void_canhui(request: Request):
    require_roles("管理员", "审核员")(request)
    canhui_id = int(request.query_params.get("id", 0))
    result = canhui_service.void(canhui_id)
    return {"ok": True, "msg": result["msg"]}


@router.post("/add-manual")
async def add_manual(request: Request):
    require_roles("管理员", "审核员")(request)
    import json
    body = await request.body()
    try:
        body = json.loads(body) if body else {}
    except ValueError:
        body = {}
    result = canhui_service.add_manual(
        body.get("huodong_id"), body.get("xing_ming", ""),
        body.get("dan_wei", ""), body.get("shou_ji_phone", ""))
    return {"ok": True, "msg": "已补录台账", "id": result}
