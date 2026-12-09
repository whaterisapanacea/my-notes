from app.common.helpers import (bad_request, need_fields, not_found,
                                 now_str)
from app.dao import tongzhi_dao, huodong_dao, baoming_dao


def list_page(biao_ti="", ye=1, da_xiao=10):
    return tongzhi_dao.list_page(biao_ti, ye, da_xiao)


def add(data, fa_tiao_ren):
    need_fields(data, "biao_ti", "nei_rong", "tui_song_lei_xing")
    if len(data.biao_ti.strip()) > 50:
        bad_request("通知标题别超过50个字")
    if len(data.nei_rong.strip()) > 500:
        bad_request("通知内容别超过500个字")
    if data.tui_song_lei_xing not in ("全部会员", "指定活动"):
        bad_request("推送对象只能是全部会员或指定活动")
    huodong_id = 0
    if data.tui_song_lei_xing == "指定活动":
        if not data.tui_song_huo_dong_id:
            bad_request("指定活动推送要选活动")
        activity = huodong_dao.find_by_id(data.tui_song_huo_dong_id)
        if not activity:
            not_found("活动不存在")
        if activity["zhuang_tai"] not in ("已发布", "进行中", "已结束"):
            bad_request("活动没发布，没法通知报名者")
        huodong_id = activity["id"]
    tongzhi_id = tongzhi_dao.add(data.biao_ti.strip(),
                                 data.nei_rong.strip(),
                                 data.tui_song_lei_xing, huodong_id,
                                 fa_tiao_ren, now_str())
    return tongzhi_id, _target_count(data.tui_song_lei_xing, huodong_id)


def _target_count(lei_xing, huodong_id):
    # 推送人数统计：指定活动按该活动有效报名数，全部会员按账号数
    if lei_xing == "指定活动" and huodong_id:
        rows = baoming_dao.list_page(huodong_id, "", "", "", "", "",
                                    "", ye=1, da_xiao=1)
        return rows["total"]
    from app.dao import user_dao
    return user_dao.list_page("", ye=1, da_xiao=1)["total"]


def preview_target(data):
    # 发送前预览推送人数，页面确认弹窗用
    lei_xing = data.tui_song_lei_xing
    huodong_id = 0
    if lei_xing == "指定活动":
        if not data.tui_song_huo_dong_id:
            bad_request("指定活动推送要选活动")
        activity = huodong_dao.find_by_id(data.tui_song_huo_dong_id)
        if not activity:
            not_found("活动不存在")
        huodong_id = activity["id"]
    return _target_count(lei_xing, huodong_id)


def void(tongzhi_id):
    row = tongzhi_dao.find_by_id(tongzhi_id)
    if not row:
        not_found("通知不存在")
    if row["zhuang_tai"] == "已作废":
        bad_request("这条通知已经作废了")
    tongzhi_dao.void(tongzhi_id)
    return {"msg": "通知已作废"}


def count_today():
    from app.dao import tongzhi_dao
    return tongzhi_dao.count_today()


def recent(ye=1, da_xiao=10):
    # 最近通知，看板角标用
    return tongzhi_dao.list_page("", ye, da_xiao)
