from datetime import datetime

from app.common.helpers import now_str
from app.dao import baoming_dao, canhui_dao, huodong_dao


def auto_flow():
    # 启动时扫一遍：按时间把状态推下去
    # 已发布且开始时间到 -> 进行中；进行中且结束时间过 -> 已结束
    changed = {"to_open": 0, "to_end": 0}
    page = huodong_dao.list_page("", 0, "已发布", "", "", ye=1, da_xiao=500)
    for a in page["rows"]:
        start = _parse(a["kaishi_shijian"])
        if start and start <= datetime.now():
            huodong_dao.update_status(a["id"], "进行中")
            changed["to_open"] += 1
    page = huodong_dao.list_page("", 0, "进行中", "", "", ye=1, da_xiao=500)
    for a in page["rows"]:
        end = _parse(a["jieshu_shijian"])
        if end and end < datetime.now():
            huodong_dao.update_status(a["id"], "已结束")
            changed["to_end"] += 1
    return changed


def cancel_voids(huodong_id):
    # 活动取消时，把没走的报名和台账一并作废，别留半拉子数据
    from app.services import baoming_service
    baoming_service.void_by_huodong(huodong_id)


def _parse(value):
    from app.services.huodong_service import parse_time
    return parse_time(value)
