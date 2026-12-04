import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

import uvicorn

from app.main import app


URL = "http://localhost:8080"


def _wait_ready():
    # 等服务真正可访问，最多等 60 秒
    for _ in range(120):
        try:
            urllib.request.urlopen(URL, timeout=1)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def _open_browser():
    if not _wait_ready():
        return
    # PyInstaller 解包环境下 webbrowser 定位浏览器可能失败，两种都试
    try:
        webbrowser.open(URL)
    except Exception:
        pass
    if sys.platform == "win32":
        # 兜底：用 Windows start 命令打开默认浏览器
        subprocess.Popen(["cmd", "/c", "start", "", URL], shell=True)


# exe 双击运行时以代码方式启动 uvicorn，服务就绪后自动打开浏览器
threading.Thread(target=_open_browser, daemon=True).start()
uvicorn.run(app, host="127.0.0.1", port=8080)
