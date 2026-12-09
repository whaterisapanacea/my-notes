from fastapi import APIRouter, Request

from app.common.auth import require_roles
from app.services import workload_service

router = APIRouter(prefix="/workload")


@router.get("/auditor")
def auditor(request: Request, start="", end=""):
    require_roles("管理员")(request)
    return workload_service.auditor_stats(start, end)


@router.get("/signer")
def signer(request: Request):
    require_roles("管理员")(request)
    return workload_service.signer_stats()
