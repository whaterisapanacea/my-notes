from datetime import datetime

from app.common.activity_status import (can_flow, deletable, editable,
                                        hint as status_hint)
from app.common.helpers import (bad_request, conflict, not_found,
                                 now_str)
from app.dao import huodong_dao, fenlei_dao, moban_dao


def parse_time(value):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def list_page(ming_cheng="", fenlei_id=0, zhuang_tai="",
              start="", end="", ye=1, da_xiao=10):
    return huodong_dao.list_page(ming_cheng, fenlei_id, zhuang_tai,
                                 start, end, ye, da_xiao)


def get(huodong_id):
    row = huodong_dao.find_by_id(huodong_id)
    if not row:
        not_found("活动不存在")
    return row


def add(data):
    check_form(data)
    fenlei_id = data.fenlei_id or 0
    if fenlei_id and not fenlei_dao.find_by_id(fenlei_id):
        bad_request("活动分类不存在")
    if _name_taken(data.ming_cheng.strip(), 0):
        conflict("活动名称已经有了，换一个或改个年份")
    huodong_id = huodong_dao.add(data.ming_cheng.strip(), fenlei_id,
                                 data.kaishi_shijian, data.jieshu_shijian,
                                 data.di_zhi.strip(), data.jianjie.strip(),
                                 data.bao_ming_shang_xian, data.moban_id)
    return huodong_id


def update(huodong_id, data):
    old = get(huodong_id)
    if not editable(old["zhuang_tai"]):
        bad_request("只有草稿状态的活动才能编辑，先取消发布再改")
    check_form(data)
    fenlei_id = data.fenlei_id or 0
    if fenlei_id and not fenlei_dao.find_by_id(fenlei_id):
        bad_request("活动分类不存在")
    if _name_taken(data.ming_cheng.strip(), huodong_id):
        conflict("活动名称已经有了")
    huodong_dao.update_fields(huodong_id, data.ming_cheng.strip(),
                              fenlei_id, data.kaishi_shijian,
                              data.jieshu_shijian, data.di_zhi.strip(),
                              data.jianjie.strip(),
                              data.bao_ming_shang_xian)


def delete(huodong_id):
    old = get(huodong_id)
    if not deletable(old["zhuang_tai"]):
        bad_request("活动已发布，不能直接删除，先取消发布")
    huodong_dao.delete(huodong_id)


def change_status(huodong_id, target):
    old = get(huodong_id)
    if not can_flow(old["zhuang_tai"], target):
        bad_request("活动不能从「%s」变更为「%s」"
                    % (old["zhuang_tai"], target))
    if target == "已发布":
        if old["zhuang_tai"] != "草稿":
            bad_request("只有草稿能发布")
        problems = check_publishable(huodong_id)
        if problems:
            bad_request("活动信息还不完整：%s" % "、".join(problems))
        huodong_dao.update_status(huodong_id, target, now_str())
        return
    if target == "进行中":
        start = parse_time(old["kaishi_shijian"])
        if start and start > datetime.now():
            bad_request("活动还没到开始时间，不能提前置为进行中")
    if target == "已结束":
        bao = _huodong_baoming(old["id"])
        if bao.get("待审核", 0) > 0:
            bad_request("还有 %d 条报名没审核，先审完再结束"
                       % bao.get("待审核", 0))
    if target == "已取消":
        # 取消活动报名全作废，别留半拉子数据在台账里
        from app.services import flow_service
        flow_service.cancel_voids(huodong_id)
    huodong_dao.update_status(huodong_id, target)


def check_publishable(huodong_id):
    # 发布前完整检查：时间、地点、报名上限
    old = get(huodong_id)
    problems = []
    if not old["kaishi_shijian"]:
        problems.append("活动开始时间")
    if not old["jieshu_shijian"]:
        problems.append("活动结束时间")
    if not old["di_zhi"].strip():
        problems.append("活动地点")
    if not 1 <= old["bao_ming_shang_xian"] <= 9999:
        problems.append("报名上限")
    start = parse_time(old["kaishi_shijian"])
    end = parse_time(old["jieshu_shijian"])
    if start and end and end <= start:
        problems.append("结束时间要晚于开始时间")
    return problems


def check_form(data):
    if not data.ming_cheng.strip():
        bad_request("活动名称不能为空")
    if not data.di_zhi.strip():
        bad_request("活动地点不能为空")
    start = parse_time(data.kaishi_shijian)
    end = parse_time(data.jieshu_shijian)
    if not start or not end:
        bad_request("活动时间格式不对，填 2026-12-20 09:00 这种")
    if end <= start:
        bad_request("结束时间必须晚于开始时间")
    if not 1 <= data.bao_ming_shang_xian <= 9999:
        bad_request("报名上限要在 1 到 9999 之间")
    if len(data.ming_cheng.strip()) > 60:
        bad_request("活动名称别超过60个字")
    if len(data.jianjie.strip()) > 500:
        bad_request("活动简介别超过500个字")
    if data.moban_id:
        _check_moban(data.moban_id)


def _check_moban(moban_id):
    moban = moban_dao.find_by_id(moban_id)
    if not moban:
        bad_request("报名表单模板不存在")
    if not moban["fields"]:
        bad_request("模板里一个字段都没有，先去配字段")


def _name_taken(name, exclude_id):
    page = huodong_dao.list_page(name, 0, "", "", "", ye=1, da_xiao=5)
    for row in page["rows"]:
        if row["id"] != exclude_id and row["ming_cheng"] == name:
            return True
    return False


def _huodong_baoming(huodong_id):
    from app.dao import baoming_dao
    return baoming_dao.count_by_huodong(huodong_id)


def public_list(ye=1, da_xiao=20):
    return huodong_dao.public_list(ye, da_xiao)


def public_detail(huodong_id):
    row = huodong_dao.find_public(huodong_id)
    if not row:
        not_found("活动不存在或还没发布")
    row = dict(row)
    moban_id = row["moban_id"]
    if not moban_id:
        # 没选模板的活动用第一个模板顶一下，别让报名页开天窗
        mobans = moban_dao.list_page("", ye=1, da_xiao=100)["rows"]
        moban_id = mobans[0]["id"] if mobans else 0
    row["moban"] = moban_dao.find_by_id(moban_id) if moban_id else None
    from app.common.window import can_baoming, days_left
    row["can_baoming"] = can_baoming(row)
    row["days_left"] = days_left(row)
    bao = _huodong_baoming(row["id"])
    row["baoming_count"] = sum(bao.values())
    row["baoming_status"] = bao
    return row


def is_published(huodong_id):
    row = huodong_dao.find_by_id(huodong_id)
    return bool(row and row["zhuang_tai"] in ("已发布", "进行中"))


def list_published(ye=1, da_xiao=20):
    # 活动大厅数据，页面与导出共用
    return huodong_dao.public_list(ye, da_xiao)


def status_hint(zhuang_tai):
    return ACTION.get(zhuang_tai, "")


def status_options(cur_status):
    # 页面按当前状态渲染可点的流转按钮
    targets = FLOW.get(cur_status, [])
    return [{"target": t, "label": ACTION.get(t, t)}
            for t in targets]


def export_rows():
    # 活动清单导出，报表页用
    return huodong_dao.export_rows()
