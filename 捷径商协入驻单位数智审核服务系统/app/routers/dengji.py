"""入驻申请路由：/dengji/*。"""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.common.pagination import norm_page
from app.dao import caiLiao_qingDan_dao
from app.deps import get_current_user
from app.services import dengji_service

router = APIRouter(prefix="/dengji", tags=["dengji"])


def _biz(e):
    raise HTTPException(status_code=400, detail=e.msg)


@router.get("/list")
def lie(user: dict = Depends(get_current_user), mingCheng: str = "",
        daima: str = "", leixing: str = "", hangYe: str = "",
        diFang: str = "", zhuangTai: str = "", kaishi: str = "",
        jieshu: str = "", ye: int = 1, daXiao: int = 10):
    ye, da_xiao = norm_page(ye, daXiao)
    params = {"mingCheng": mingCheng, "daima": daima, "leixing": leixing,
              "hangYe": hangYe, "diFang": diFang, "zhuangTai": zhuangTai,
              "kaishi": kaishi, "jieshu": jieshu, "ye": ye,
              "daXiao": da_xiao}
    return dengji_service.query_list(user, params)


@router.post("/add")
def tianJia(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.tian_jia(user, form or {})
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/update")
def gaiJi(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.gai_ji(user, int(form.get("id", 0)), form or {})
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/delete")
def shanChu(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.shan_chu(user, int(form.get("id", 0)))
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/chongTiJiao")
def chongTiJiao(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.chong_tiJiao(user, int(form.get("id", 0)))
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/chehui")
def cheHui(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.che_hui(user, int(form.get("id", 0)),
                                      form.get("yuanYin", ""))
    except dengji_service.BizError as e:
        _biz(e)


@router.get("/ziLiao/get")
def huiZiLiao(id: int, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.hui_ziLiao(user, id)
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/ziLiao/save")
def baoZiLiao(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.bao_ziLiao(user, int(form.get("id", 0)),
                                         form or {})
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/wenJian/upload")
async def shangWenJian(id: int = 0, leiXing: str = Form(...),
                      mingCheng: str = Form(""),
                      file: UploadFile = File(...),
                      user: dict = Depends(get_current_user)):
    try:
        return await dengji_service.shang_wenJian(user, id, file,
                                                  leiXing, mingCheng)
    except dengji_service.BizError as e:
        _biz(e)


@router.get("/xinXi")
def xinXi(id: int, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.xinXi(user, id)
    except dengji_service.BizError as e:
        _biz(e)


@router.get("/wenJian/list")
def lieWenJian(id: int, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.lie_wenJian(user, id)
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/wenJian/delete")
def shanWenJian(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.shan_wenJian(user, int(form.get("id", 0)))
    except dengji_service.BizError as e:
        _biz(e)


@router.get("/wenJian/download")
def xiazaiWenJian(id: int, user: dict = Depends(get_current_user)):
    from fastapi.responses import FileResponse
    try:
        wen = dengji_service.xiazai_wenJian(user, id)
    except dengji_service.BizError as e:
        raise HTTPException(status_code=400, detail=e.msg)
    return FileResponse(wen["wenJianDao"], filename=wen["wenJianMingCheng"])


@router.get("/qingDan/list")
def lieQingDan(user: dict = Depends(get_current_user)):
    """材料清单模板，按主体类型分组。"""
    return {"list": caiLiao_qingDan_dao.list_qingDan()}


@router.post("/qingDan/add")
def tianQingDan(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.tian_qingDan(user, form or {})
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/qingDan/update")
def gaiQingDan(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.gai_qingDan(user, int(form.get("id", 0)), form or {})
    except dengji_service.BizError as e:
        _biz(e)


@router.post("/qingDan/delete")
def shanQingDan(form: dict, user: dict = Depends(get_current_user)):
    try:
        return dengji_service.shan_qingDan(user, int(form.get("id", 0)))
    except dengji_service.BizError as e:
        _biz(e)


@router.get("/moban/daoru")
def daoRuMoban(user: dict = Depends(get_current_user)):
    """下载批量导入模板。"""
    from fastapi import Response
    from app.services.daoru_daochu_service import download_daoru_moban
    return Response(
        content=download_daoru_moban().encode("utf-8-sig"),
        media_type="text/csv",
        headers={"Content-Disposition":
                 "attachment; filename=daoru-moban.csv"},
    )


@router.post("/daoru")
async def daoRu(file: UploadFile = File(...),
               user: dict = Depends(get_current_user)):
    """批量导入申请 CSV，逐行校验后成单。"""
    from app.services.daoru_daochu_service import import_from_csv
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="文件是空的")
    text = None
    for enc in ("utf-8-sig", "gbk"):
        try:
            text = content.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        raise HTTPException(
            status_code=400,
            detail="文件编码不对，请用记事本另存为 UTF-8 或 GBK")
    try:
        return import_from_csv(user, text)
    except BizError as e:
        raise HTTPException(status_code=400, detail=e.msg)


@router.get("/daochu")
def daoChu(user: dict = Depends(get_current_user), mingCheng: str = "",
          daima: str = "", leixing: str = "", hangYe: str = "",
          diFang: str = "", zhuangTai: str = "", kaishi: str = "",
          jieshu: str = ""):
    """按筛选条件导出申请列表 CSV。"""
    from fastapi import Response
    from app.services.daoru_daochu_service import export_list
    params = {"mingCheng": mingCheng, "daima": daima, "leixing": leixing,
              "hangYe": hangYe, "diFang": diFang, "zhuangTai": zhuangTai,
              "kaishi": kaishi, "jieshu": jieshu}
    csv_text = export_list(user, params)
    return Response(
        content=csv_text.encode("utf-8-sig"),
        media_type="text/csv",
        headers={"Content-Disposition":
                 "attachment; filename=dengji-daochu.csv"},
    )
