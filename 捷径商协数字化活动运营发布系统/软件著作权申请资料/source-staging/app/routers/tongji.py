from fastapi import APIRouter, Request

from app.common.auth import require_roles
from app.services import tongji_service

router = APIRouter(prefix="/tongji")


@router.get("/overview")
def overview(request: Request, start="", end=""):
    require_roles("管理员", "审核员")(request)
    return tongji_service.overview(start, end)


@router.get("/bystatus")
def by_status(request: Request):
    require_roles("管理员", "审核员")(request)
    return tongji_service.by_status()


@router.get("/bytype")
def by_type(request: Request, start="", end=""):
    require_roles("管理员", "审核员")(request)
    return tongji_service.by_type(start, end)


@router.get("/bymonth")
def by_month(request: Request, start="", end=""):
    require_roles("管理员", "审核员")(request)
    return tongji_service.by_month(start, end)


@router.get("/trend")
def trend(request: Request, months: int = 6):
    require_roles("管理员", "审核员")(request)
    return tongji_service.trend(months)


@router.get("/today")
def today(request: Request):
    require_roles("管理员", "审核员")(request)
    from app.services import audit_service
    return audit_service.today_stats()


@router.get("/recent")
def recent(request: Request, ye: int = 1, da_xiao: int = 8):
    require_roles("管理员", "审核员")(request)
    return tongji_service.recent(ye, da_xiao)


@router.get("/total")
def total(request: Request):
    require_roles("管理员", "审核员")(request)
    return tongji_service.total_cards()


@router.get("/rank")
def rank(request: Request, limit: int = 10):
    require_roles("管理员", "审核员")(request)
    from app.services import rank_service
    return rank_service.activity_signin_rank(limit)


@router.get("/load")
def load(request: Request):
    require_roles("管理员", "审核员")(request)
    from app.services import rank_service
    return rank_service.huodong_load()


@router.get("/activity")
def activity_detail(request: Request, id: int = 0):
    require_roles("管理员", "审核员")(request)
    return tongji_service.activity_detail(id)
