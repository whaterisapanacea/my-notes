"""多级审核路由：/shenHe/*。"""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.deps import get_current_user
from app.services import shenHe_service

router = APIRouter(prefix="/shenHe", tags=["shenHe"])


def _biz(e):
    raise HTTPException(status_code=400, detail=e.msg)


@router.get("/daiBan")
def daiBan(user: dict = Depends(get_current_user)):
    return shenHe_service.dai_ban(user)


@router.get("/liuCheng")
def lieLiuCheng(user: dict = Depends(get_current_user)):
    return shenHe_service.lie_liuCheng(user)


@router.post("/liuCheng")
def peiZhiLiuCheng(form: dict, user: dict = Depends(get_current_user)):
    try:
        return shenHe_service.peizhi_liuCheng(
            user, int(form.get("xuHao", 0)), form.get("huanJie", ""),
            form.get("shenHeRenId"), form.get("beiZhu", ""))
    except shenHe_service.BizError as e:
        _biz(e)


@router.post("/liuCheng/delete")
def shanLiuCheng(form: dict, user: dict = Depends(get_current_user)):
    try:
        return shenHe_service.shan_chu_liuCheng(user,
                                                int(form.get("xuHao", 0)))
    except shenHe_service.BizError as e:
        _biz(e)


@router.get("/jieDuan")
def lieJieDuan(id: int, user: dict = Depends(get_current_user)):
    try:
        return shenHe_service.lie_jieDuan(user, id)
    except shenHe_service.BizError as e:
        _biz(e)


@router.post("/batchTiJiao")
def batchTiJiao(form: dict, user: dict = Depends(get_current_user)):
    """批量审核：勾选多条待办，逐条走审核逻辑，汇总结果。"""
    ids = form.get("ids") or []
    if isinstance(ids, str):
        ids = [int(x) for x in ids.split(",") if x.strip()]
    else:
        ids = [int(x) for x in ids]
    if not ids:
        raise HTTPException(status_code=400, detail="没有勾选任何待办")
    yiJian = (form.get("yiJian") or "").strip()
    if not yiJian:
        raise HTTPException(status_code=400, detail="审核意见必填")
    jieGuo = form.get("jieGuo") or ""
    if jieGuo not in ("tongguo", "bohui"):
        raise HTTPException(status_code=400, detail="审核结果不对")
    boHuiYuanYin = (form.get("boHuiYuanYin") or "").strip()
    if jieGuo == "bohui" and not boHuiYuanYin:
        raise HTTPException(status_code=400, detail="驳回必须写原因")

    okList = []
    failList = []
    for dengji_id in ids:
        try:
            r = shenHe_service.ti_jiao(user, dengji_id, yiJian,
                                   jieGuo, boHuiYuanYin)
            okList.append({"id": dengji_id, **r})
        except shenHe_service.BizError as e:
            failList.append({"id": dengji_id, "msg": e.msg})
    from app.common.bianHao import now_str
    from app.dao import riZhi_dao
    riZhi_dao.add("piliangShenHe", user["xingMing"], user["id"], "",
                  f"批量审核：成功 {len(okList)} 条，"
                  f"失败 {len(failList)} 条", now_str())
    return {"okList": okList, "failList": failList,
            "success": len(okList), "failed": len(failList)}


@router.get("/daiBanCount")
def daiBanCount(user: dict = Depends(get_current_user)):
    """全部待办数，导航角标用。"""
    return {"count": shenHe_dao.daiBan_count_all()}


@router.get("/woJieDuan")
def woJieDuan(user: dict = Depends(get_current_user)):
    """审核员自己审过的记录。"""
    return shenHe_service.lie_jieDuan_by_reviewer(user)


@router.post("/tuiHui")
def tuiHui(form: dict, user: dict = Depends(get_current_user)):
    try:
        return shenHe_service.tui_hui(user, int(form.get("id", 0)))
    except shenHe_service.BizError as e:
        _biz(e)


@router.post("/tiJiao")
def tiJiao(form: dict, user: dict = Depends(get_current_user)):
    try:
        return shenHe_service.ti_jiao(user, int(form.get("id", 0)),
                                      form.get("yiJian", ""),
                                      form.get("jieGuo", ""),
                                      form.get("boHuiYuanYin", ""))
    except shenHe_service.BizError as e:
        _biz(e)
