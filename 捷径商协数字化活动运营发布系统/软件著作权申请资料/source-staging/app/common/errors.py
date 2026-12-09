import logging

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from app.common.response import error_body


async def http_error_handler(request: Request, exc: HTTPException):
    # 业务校验失败统一按 400/404/409 返回，页面提示读 msg
    return JSONResponse(error_body(exc), status_code=exc.status_code,
                        headers=exc.headers)


async def unhandled_error_handler(request: Request, exc: Exception):
    # 兜底：真出异常时别把堆栈甩给前端
    logging.getLogger("app").exception("接口异常: %s", exc)
    return JSONResponse({"ok": False, "msg": "服务器开小差了，稍后再试"},
                        status_code=500)
