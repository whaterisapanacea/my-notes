"""操作历史路由：/liShi/*，只读。"""

from fastapi import APIRouter, Depends

from app.common.pagination import norm_page
from app.deps import get_current_user
from app.services import liShi_service

router = APIRouter(prefix="/liShi", tags=["liShi"])


@router.get("/list")
def lie(user: dict = Depends(get_current_user),
        guanLianBianHao: str = "", caoZuoLeiXing: str = "",
        caoZuoRen: str = "", kaishi: str = "", jieshu: str = "",
        ye: int = 1, daXiao: int = 10):
    ye, da_xiao = norm_page(ye, daXiao)
    params = {"guanLianBianHao": guanLianBianHao,
              "caoZuoLeiXing": caoZuoLeiXing, "caoZuoRen": caoZuoRen,
              "kaishi": kaishi, "jieshu": jieshu, "ye": ye,
              "daXiao": da_xiao}
    return liShi_service.query_list(params)


@router.get("/denglu")
def dengluHistory(user: dict = Depends(get_current_user),
                  ye: int = 1, daXiao: int = 10):
    """登录历史：登录/登出记录，账号维度追溯。"""
    return liShi_service.lie_denglu_history(user, {"ye": ye, "daXiao": daXiao})


@router.get("/leiXing")
def lieLeiXing(user: dict = Depends(get_current_user)):
    return liShi_service.lie_leiXing()
