"""台账导出路由：/taiZhang/*。"""

from fastapi import APIRouter, Depends, HTTPException, Response

from app.deps import get_current_user
from app.services import taiZhang_service

router = APIRouter(prefix="/taiZhang", tags=["taiZhang"])


@router.get("/daochu")
def daoChu(user: dict = Depends(get_current_user), mingCheng: str = "",
          daima: str = "", leixing: str = "", hangYe: str = "",
          diFang: str = "", zhuangTai: str = "", kaishi: str = "",
          jieshu: str = ""):
    params = {"mingCheng": mingCheng, "daima": daima, "leixing": leixing,
              "hangYe": hangYe, "diFang": diFang, "zhuangTai": zhuangTai,
              "kaishi": kaishi, "jieshu": jieshu}
    try:
        csv_text = taiZhang_service.dao_chu(params)
    except taiZhang_service.BizError as e:
        raise HTTPException(status_code=400, detail=e.msg)
    return Response(
        content=csv_text.encode("utf-8-sig"),
        media_type="text/csv",
        headers={"Content-Disposition":
                 "attachment; filename=taizhang.csv"},
    )
