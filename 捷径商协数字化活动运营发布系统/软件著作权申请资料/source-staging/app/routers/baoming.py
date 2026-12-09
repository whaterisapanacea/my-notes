from fastapi import APIRouter, Request

from app.common.auth import require_roles
from app.models import (BaomingSubmitIn, ReauditIn, ShenHeIn)
from app.services import (audit_service, baoming_service,
                         tongji_service)

router = APIRouter(prefix="/baoming")


@router.post("/submit")
def submit_baoming(data: BaomingSubmitIn):
    # 公开端点：会员在大厅提交报名，不需要登录
    result = baoming_service.submit(data, data.huodong_id)
    return {"ok": True, "msg": result["msg"]}


@router.get("/search")
def search_baoming(request: Request, huodong_id: int = 0, xing_ming="",
                   dan_wei="", shou_ji="", zhuang_tai="", start="",
                   end="", ye: int = 1, da_xiao: int = 10):
    require_roles("管理员", "审核员")(request)
    return baoming_service.search(huodong_id, xing_ming, dan_wei,
                                  shou_ji, zhuang_tai, start, end,
                                  ye, da_xiao)


@router.get("/list")
def list_baoming(request: Request, huodong_id: int = 0, zhuang_tai="",
                 ye: int = 1, da_xiao: int = 10):
    require_roles("管理员", "审核员")(request)
    return baoming_service.list_by_huodong(huodong_id, zhuang_tai,
                                           ye, da_xiao)


@router.get("/export-search")
def export_search(request: Request, huodong_id: int = 0, xing_ming="",
                  dan_wei="", shou_ji="", zhuang_tai="", start="",
                  end=""):
    require_roles("管理员", "审核员")(request)
    from app.services import baobiao_service
    data = baobiao_service.export_search(huodong_id, xing_ming,
                                          dan_wei, shou_ji,
                                          zhuang_tai, start, end)
    import io
    from fastapi.responses import StreamingResponse
    return StreamingResponse(io.BytesIO(data),
                             media_type="application/vnd.openxmlformats-"
                             "officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition":
                                      "attachment; filename=报名检索.xlsx"})


@router.get("/pending")
def pending_baoming(request: Request, ye: int = 1, da_xiao: int = 20):
    require_roles("管理员", "审核员")(request)
    from app.dao import baoming_dao
    rows = baoming_dao.recent(ye, da_xiao)
    return {"total": len(rows), "rows": rows}


@router.get("/detail")
def detail_baoming(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    from app.dao import baoming_dao
    row = baoming_dao.find_by_id(id)
    if not row:
        from app.common.helpers import not_found
        not_found("报名记录不存在")
    return row


@router.post("/audit")
def audit_baoming(request: Request, data: ShenHeIn):
    user = require_roles("管理员", "审核员")(request)
    baoming_id = int(request.query_params.get("id", 0))
    result = baoming_service.audit(baoming_id, data, user["ming_cheng"])
    return {"ok": True, "msg": result["msg"]}


@router.post("/reaudit")
def reaudit_baoming(request: Request, data: ReauditIn):
    user = require_roles("管理员")(request)
    baoming_id = int(request.query_params.get("id", 0))
    result = baoming_service.reaudit(baoming_id, data, user["ming_cheng"])
    return {"ok": True, "msg": result["msg"]}


@router.post("/batch-audit")
async def batch_audit(request: Request):
    import json
    user = require_roles("管理员", "审核员")(request)
    body = await request.body()
    try:
        body = json.loads(body) if body else {}
    except ValueError:
        body = {}
    result = audit_service.batch_audit(
        body.get("ids", []), body.get("result", ""),
        body.get("yi_jian", ""), user["ming_cheng"])
    return {"ok": True, "msg": "已处理 %d 条" % result["done"],
            "skipped": result["skipped"]}


@router.post("/batch-void")
async def batch_void(request: Request):
    import json
    require_roles("管理员", "审核员")(request)
    body = await request.body()
    try:
        body = json.loads(body) if body else {}
    except ValueError:
        body = {}
    done = audit_service.batch_void(body.get("ids", []))
    return {"ok": True, "msg": "已作废 %d 条" % done}


@router.post("/void")
def void_baoming(request: Request):
    require_roles("管理员", "审核员")(request)
    baoming_id = int(request.query_params.get("id", 0))
    baoming_service.void(baoming_id)
    return {"ok": True, "msg": "报名已作废"}


@router.post("/fill-canhui")
def fill_canhui(request: Request):
    # 历史数据修复：审核通过了但台账没生成的，补齐
    require_roles("管理员")(request)
    huodong_id = int(request.query_params.get("id", 0))
    fixed = baoming_service.fill_canhui_from_baoming(huodong_id)
    return {"ok": True, "msg": "已补齐 %d 条台账" % fixed}
