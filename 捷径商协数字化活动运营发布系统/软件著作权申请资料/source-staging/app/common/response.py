from fastapi.responses import JSONResponse


def ok(data=None, msg="操作成功"):
    # 统一成功响应，前端按 {ok: true, ...} 解析
    body = {"ok": True, "msg": msg}
    if data is not None:
        body["data"] = data
    return JSONResponse(body)


def fail(msg, status=400):
    return JSONResponse({"ok": False, "msg": msg}, status_code=status)


def fail_not_found(msg="记录不存在"):
    return JSONResponse({"ok": False, "msg": msg}, status_code=404)


def fail_conflict(msg):
    return JSONResponse({"ok": False, "msg": msg}, status_code=409)


def error_body(exc):
    # 把 HTTPException 的 detail 转成前端好处理的形状
    return {"ok": False, "msg": str(exc.detail)}
