from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.common.errors import (http_error_handler, unhandled_error_handler)
from app.db import init_db
from app.routers import (baoming, baobiao, canhui, denglu, fenlei,
                          fujian, huodong, moban, tongji, tongzhi,
                          workload, yonghu)

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="捷径商协数字化活动运营发布系统")

app.add_exception_handler(HTTPException, http_error_handler)
app.add_exception_handler(Exception, unhandled_error_handler)

app.include_router(denglu.router)
app.include_router(yonghu.router)
app.include_router(fenlei.router)
app.include_router(huodong.router)
app.include_router(moban.router)
app.include_router(baoming.router)
app.include_router(canhui.router)
app.include_router(fujian.router)
app.include_router(tongji.router)
app.include_router(baobiao.router)
app.include_router(tongzhi.router)
app.include_router(workload.router)


class NoCacheStaticFiles(StaticFiles):
    # 页面与样式脚本一律不缓存，避免 exe 更新后浏览器还显示旧页面
    async def get_response(self, path, scope):
        resp = await super().get_response(path, scope)
        resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return resp


@app.on_event("startup")
def startup():
    init_db()
    # 顺手清一次过期会话
    try:
        from app.dao import session_dao
        session_dao.purge_expired(7)
    except Exception:
        pass
    # 按系统时间把活动状态推下去
    try:
        from app.services import flow_service
        flow_service.advance_status()
    except Exception:
        pass


@app.get("/health")
def health():
    # 启动探测用，start.bat 轮询这个口
    return {"ok": True, "msg": "服务正常"}


app.mount("/static", NoCacheStaticFiles(directory=str(STATIC_DIR)),
          name="static")


@app.get("/")
def index():
    return RedirectResponse("/static/index.html")
