# -*- coding: utf-8 -*-
"""并蒂数字化婚恋活动智能调度管理系统 入口。"""
import os

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import db
from app.common import xiao_xi
from app.routers import (
    baoMing, baoMingExtra, baoMingTongJi, baoMingYue, common, dashboard,
    dashboardMore, denglu, export, fenZu, fenZuMore, fenZuTongJi, huoDong,
    huoDongLiuTong, huiYuanQingLi, jinRi, liuTong, paiQi, paiQiMore,
    paiQiRongE, paiQiZhou, qianDao, qianDaoExtra, qianDaoMore,
    piLiangShanChu, shenHeRenWu, tongJi, tongJiExtra, tongJiLeiXing,
    tongJiZhou, zhuanChang, zuiJiaFenZu,
)

import sys

if getattr(sys, "frozen", False):
    # 静态页面随包解到 _MEIPASS；数据文件由 db.py 定位到 exe 同级
    STATIC_DIR = os.path.join(getattr(sys, "_MEIPASS", ""), "app", "static")
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    STATIC_DIR = os.path.join(BASE_DIR, "app", "static")

app = FastAPI(title="并蒂数字化婚恋活动智能调度管理系统")


@app.on_event("startup")
def shi_que_huan_jing():
    db.init_db()


@app.exception_handler(Exception)
def yi_chang(request, exc):  # noqa: N802
    """接口层没接住的异常统一回一句人话，避免前端只看到 500。"""
    return JSONResponse(
        status_code=500,
        content=xiao_xi(ok=False, msg="服务器内部出错了，请稍后再试"),
    )


@app.get("/")
def shouye(request: Request):
    """根路径按登录状态分流：没登录去登录页，登录了去首页。"""
    token = request.headers.get("Authorization", "")
    if token.startswith("Bearer "):
        token = token[7:]
    if token:
        conn = db.get_conn()
        try:
            row = conn.execute(
                "SELECT 1 FROM denglu_session WHERE token = ? AND shi_xiao = 1",
                (token,),
            ).fetchone()
        finally:
            conn.close()
        if row:
            return FileResponse(os.path.join(STATIC_DIR, "dashboard.html"))
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


app.include_router(denglu.router)
app.include_router(zhuanChang.router)
app.include_router(common.router)
app.include_router(liuTong.router)
app.include_router(huoDong.router)
app.include_router(huoDongLiuTong.router)
app.include_router(baoMing.router)
app.include_router(dashboard.router)
app.include_router(dashboardMore.router)
app.include_router(jinRi.router)
app.include_router(export.router)
app.include_router(fenZu.router)
app.include_router(fenZuMore.router)
app.include_router(fenZuTongJi.router)
app.include_router(paiQi.router)
app.include_router(paiQiMore.router)
app.include_router(paiQiRongE.router)
app.include_router(paiQiZhou.router)
app.include_router(qianDao.router)
app.include_router(qianDaoExtra.router)
app.include_router(qianDaoMore.router)
app.include_router(tongJi.router)
app.include_router(tongJiExtra.router)
app.include_router(tongJiLeiXing.router)
app.include_router(tongJiZhou.router)
app.include_router(zuiJiaFenZu.router)
app.include_router(shenHeRenWu.router)
app.include_router(baoMingExtra.router)
app.include_router(baoMingTongJi.router)
app.include_router(baoMingYue.router)
app.include_router(huiYuanQingLi.router)
app.include_router(piLiangShanChu.router)

@app.get("/{page}.html")
def ye_mian(page: str, request: Request):
    """各功能页直接按路径访问：/dashboard.html、/zhuanChang.html 等。"""
    path = os.path.join(STATIC_DIR, page + ".html")
    if not os.path.isfile(path):
        return JSONResponse(status_code=404,
                           content=xiao_xi(ok=False, msg="页面不存在"))
    return FileResponse(path)


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


if __name__ == "__main__":
    # 双击 exe 直跑时自己把 uvicorn 起起来；被 uvicorn import 时不会执行本块
    import socket
    import uvicorn

    port = 8080
    while port < 8180:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.5)
            if s.connect_ex(("127.0.0.1", port)) != 0:
                break
        port += 1
    def _open_browser():
        import time
        time.sleep(2.5)
        import webbrowser
        webbrowser.open("http://127.0.0.1:" + str(port))

    import threading
    threading.Thread(target=_open_browser, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=port)
