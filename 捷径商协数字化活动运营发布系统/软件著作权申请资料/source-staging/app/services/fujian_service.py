import os
import shutil
import uuid

from app.common.helpers import bad_request, not_found, now_str
from app.db import DATA_DIR
from app.dao import fujian_dao, huodong_dao

UPLOAD_DIR = DATA_DIR / "uploads"
MAX_SIZE = 20 * 1024 * 1024
ALLOWED = {
    ".pdf": "PDF文档",
    ".doc": "Word文档",
    ".docx": "Word文档",
    ".xls": "Excel表格",
    ".xlsx": "Excel表格",
    ".png": "图片",
    ".jpg": "图片",
    ".jpeg": "图片",
    ".gif": "图片",
    ".txt": "文本文件",
}


def upload(huodong_id, file, shang_chuan_ren):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    activity = huodong_dao.find_by_id(huodong_id)
    if not activity:
        not_found("活动不存在")
    if activity["zhuang_tai"] == "已结束":
        bad_request("活动已结束，不能再传附件")
    filename = file.filename or ""
    check_name(filename)
    suffix = os.path.splitext(filename)[1].lower()
    if suffix not in ALLOWED:
        bad_request("只支持 PDF、Word、Excel、图片和文本文件")
    # 流式读，别把整个文件先怼进内存
    total = 0
    tmp_path = UPLOAD_DIR / ("tmp_%s%s" % (uuid.uuid4().hex, suffix))
    try:
        with open(tmp_path, "wb") as out:
            while True:
                chunk = file.file.read(1024 * 256)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_SIZE:
                    out.close()
                    tmp_path.unlink(missing_ok=True)
                    bad_request("文件超过20MB了，压缩后再传")
                out.write(chunk)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        bad_request("文件读取失败，再传一次试试")
    try:
        fujian_id = fujian_dao.add(huodong_id, filename,
                                   ALLOWED[suffix], total,
                                   shang_chuan_ren, now_str())
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise
    # 库先落，文件名带上附件id，以后按 id 就能找到文件
    shutil.move(str(tmp_path),
                str(UPLOAD_DIR / _stored_name(fujian_id, suffix)))
    return fujian_id


def _stored_name(fujian_id, suffix):
    return "fujian_%d_%s%s" % (fujian_id, uuid.uuid4().hex[:8], suffix)


def list_page(huodong_id=0, wen_jian_ming="", ye=1, da_xiao=50):
    return fujian_dao.list_page(huodong_id, wen_jian_ming, ye, da_xiao)


def delete(fujian_id):
    row = fujian_dao.find_by_id(fujian_id)
    if not row:
        not_found("附件不存在")
    activity = huodong_dao.find_by_id(row["huodong_id"])
    if activity and activity["zhuang_tai"] == "已结束":
        bad_request("活动已结束，附件不能删")
    fujian_dao.delete(fujian_id)
    # 文件名里的随机段对不上，按活动号+附件id 前缀清一遍
    for path in UPLOAD_DIR.glob(
            "fujian_%d_*" % row["huodong_id"]):
        if path.stem.startswith("fujian_%d_%d"
                                % (row["huodong_id"], row["id"])):
            path.unlink(missing_ok=True)
            break


def get_path(fujian_id):
    row = fujian_dao.find_by_id(fujian_id)
    if not row:
        not_found("附件不存在")
    # 随机段没法反推，按活动号+附件id 前缀找
    hits = list(UPLOAD_DIR.glob(
        "fujian_%d_%d_*" % (row["huodong_id"], row["id"])))
    if not hits:
        not_found("附件文件丢了，可能被人手动删过")
    return row, hits[0]


def check_name(filename):
    # 文件名不能带路径分隔符，免得有人传个 ../ 往外写
    if not filename or "/" in filename or "\\" in filename:
        from app.common.helpers import bad_request
        bad_request("文件名不合法")
    return True


def list_by_huodong(huodong_id, ye=1, da_xiao=50):
    return fujian_dao.list_page(huodong_id, "", ye, da_xiao)


def stats():
    # 看板角标用：附件总数与类型分布
    return {
        "count": fujian_dao.list_page("", ye=1, da_xiao=1)["total"],
        "total_size": _size_text(fujian_dao.total_size()),
        "by_type": fujian_dao.count_by_type(),
    }


def recent(ye=1, da_xiao=10):
    return fujian_dao.recent(ye, da_xiao)


def _size_text(size):
    if size < 1024:
        return "%d B" % size
    if size < 1024 * 1024:
        return "%.1f KB" % (size / 1024.0)
    return "%.1f MB" % (size / 1024.0 / 1024.0)
