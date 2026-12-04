import sqlite3
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import db
from app.routers import (
    baobiao,
    cha_e,
    dingdan,
    duizhang,
    fapiao,
    kanban,
    kecheng,
    qudao,
    ribao,
    shuiwu,
    tuifei,
    xiaoqu,
    yujing,
    zhifu,
)

app = FastAPI(title="三知三晓经营分析与财务对账系统")

app.include_router(xiaoqu.router)
app.include_router(kecheng.router)
app.include_router(qudao.router)
app.include_router(kanban.router)
app.include_router(zhifu.router)
app.include_router(dingdan.router)
app.include_router(duizhang.router)
app.include_router(cha_e.router)
app.include_router(tuifei.router)
app.include_router(fapiao.router)
app.include_router(shuiwu.router)
app.include_router(baobiao.router)
app.include_router(yujing.router)
app.include_router(ribao.router)

STATIC_DIR = Path(__file__).resolve().parent / "static"


@app.on_event("startup")
def shou_ci_qi_dong():
    db.init_db()


@app.get("/")
def dao_home():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
