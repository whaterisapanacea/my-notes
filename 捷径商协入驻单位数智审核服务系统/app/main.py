"""FastAPI 入口：静态页面托管、启动建库、路由注册。

开发运行：python -m uvicorn app.main:app --port 8080
打包后直接双击 exe，内部以代码方式起 uvicorn。
"""

import sys
from pathlib import Path

import threading

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import init_db
from app.routers import (auth, bianGeng, dangAn, dengji, liShi,
                         shenHe, taiZhang, tongJi, yongHu, ziDian)

STATIC_DIR = Path(__file__).resolve().parent / "static"

# 打包后静态资源随 exe 解包到 _MEIPASS/static
if getattr(sys, "frozen", False):
    STATIC_DIR = Path(getattr(sys, "_MEIPASS", "")) / "static"

app = FastAPI(title="捷径商协入驻单位数智审核服务系统", docs_url=None)


from fastapi.responses import JSONResponse


@app.exception_handler(ValueError)
def value_error_handler(request, exc):
    # 表单校验失败统一转 400，把提示原样返回给前端
    return JSONResponse(status_code=400, content={"detail": str(exc)})

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)),
          name="static")

app.include_router(auth.router)
app.include_router(dengji.router)
app.include_router(shenHe.router)
app.include_router(dangAn.router)
app.include_router(bianGeng.router)
app.include_router(liShi.router)
app.include_router(tongJi.router)
app.include_router(taiZhang.router)
app.include_router(yongHu.router)
app.include_router(ziDian.router)


@app.on_event("startup")
def _startup():
    init_db()


@app.get("/")
def index_page():
    return FileResponse(str(STATIC_DIR / "index.html"))


# 浏览器自动请求的站点图标，内联 SVG，不额外带文件
FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
    '<rect width="24" height="24" rx="4" fill="#122b38"/>'
    '<path d="M12 4L6.5 8 12 12l5.5-4z" fill="#4fa3c2"/>'
    '<path d="M6.5 10.5L12 14l5.5-3.5v4L12 18l-5.5-3.5z" fill="#fff"/>'
    '</svg>'
)


@app.get("/favicon.ico")
def favicon():
    from fastapi.responses import Response
    return Response(content=FAVICON_SVG.encode("utf-8"),
                    media_type="image/svg+xml")


def run_server():
    """打包成 exe 后由这个函数拉起服务：端口被占自动顺延，起服务后自动打开浏览器。"""
    import socket
    import threading
    import time
    import webbrowser
    import uvicorn

    # 端口顺延：8080 被占就试 8081、8082……不杀占用进程
    port = 8080
    for _ in range(100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                break
        port += 1
    else:
        print("8080 起连续 100 个端口都被占用，启动失败")
        input("按回车退出…")
        return

    def serve():
        uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")

    threading.Thread(target=serve, daemon=True).start()

    # 等端口真的通了再开浏览器，最多等 60 秒
    for _ in range(60):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                break
        time.sleep(1)
    webbrowser.open(f"http://127.0.0.1:{port}")
    print(f"服务已启动：http://127.0.0.1:{port}")
    print("关闭本窗口即可停止服务")
    # 主线程保持存活，否则进程退出会把服务线程一起带走
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("服务已停止")


if __name__ == "__main__":
    run_server()
