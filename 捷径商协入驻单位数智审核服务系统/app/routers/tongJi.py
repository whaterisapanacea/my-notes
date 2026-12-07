"""统计看板路由：/tongJi/*。"""

from fastapi import APIRouter, Depends

from app.deps import get_current_user
from app.services import tongJi_service

router = APIRouter(prefix="/tongJi", tags=["tongJi"])

QUJI_OK = ("quanBu", "benyue", "benji")


@router.get("/kanBan")
def kanBan(user: dict = Depends(get_current_user), qiuJi: str = "quanBu"):
    # 统计周期传错了就按全部算，别让用户看到空白看板
    if qiuJi not in QUJI_OK:
        qiuJi = "quanBu"
    return tongJi_service.kanBan(user, qiuJi)
