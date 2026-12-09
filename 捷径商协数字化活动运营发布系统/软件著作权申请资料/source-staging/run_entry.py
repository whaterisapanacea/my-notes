import socket
import threading
import time
import webbrowser

import uvicorn

from app.main import app


def find_port():
    for p in range(8080, 8180):
        s = socket.socket()
        try:
            s.bind(("127.0.0.1", p))
            s.close()
            return p
        except OSError:
            s.close()
            continue
    return 8080


def open_browser(port):
    # 等服务就绪再开浏览器，避免用户看到启动页
    for _ in range(60):
        try:
            s = socket.socket()
            s.settimeout(1)
            s.connect(("127.0.0.1", port))
            s.close()
            webbrowser.open("http://127.0.0.1:%d/static/index.html" % port)
            return
        except OSError:
            time.sleep(1)
    webbrowser.open("http://127.0.0.1:%d/static/index.html" % port)


if __name__ == "__main__":
    port = find_port()
    print("服务端口：%d" % port)
    threading.Thread(target=open_browser, args=(port,), daemon=True).start()
    # 关掉 uvicorn 的 INFO 日志，只保留必要信息，避免控制台出现
    # Started server process 之类的进程号噪音
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="error")
