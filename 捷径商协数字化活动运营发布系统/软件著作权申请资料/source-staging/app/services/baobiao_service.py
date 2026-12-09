from app.common.excel_export import (new_book, save_bytes, set_widths,
                                     write_footer, write_header, write_rows,
                                     write_title)
from app.dao import baoming_dao, canhui_dao, huodong_dao


def export_huodong_list(rows):
    # 活动清单：名称、分类、时间、地点、状态、报名数
    wb, ws = new_book("活动清单", "活动清单")
    headers = ["序号", "活动名称", "分类", "开始时间", "结束时间",
               "地点", "状态", "报名上限", "已报名"]
    write_title(ws, "商协会活动清单", len(headers))
    write_header(ws, headers, row=2)
    data = []
    for i, r in enumerate(rows, start=1):
        data.append([i, r["ming_cheng"],
                     r["fenlei_ming_cheng"] or "未分类",
                     r["kaishi_shijian"], r["jieshu_shijian"],
                     r["di_zhi"], r["zhuang_tai"],
                     r["bao_ming_shang_xian"],
                     r["bao_ming_count"]])
    write_rows(ws, data, start_row=3)
    write_footer(ws, len(data) + 3,
                 ["合计：%d 场活动" % len(rows), "", "", "", "", "",
                  "", "", ""])
    set_widths(ws, [6, 32, 14, 17, 17, 26, 10, 10, 9])
    return save_bytes(wb)


def export_baoming(rows):
    wb, ws = new_book("报名明细报表", "报名明细")
    headers = ["序号", "活动", "姓名", "单位", "手机号", "邮箱",
               "审核状态", "审核人", "审核时间", "提交时间"]
    write_title(ws, "商协会活动报名明细表", len(headers))
    write_header(ws, headers, row=2)
    data = [[i, r["huodong_ming_cheng"], r["xing_ming"],
             r["dan_wei"], r["shou_ji_phone"],
             r["you_xiang"] or "", r["zhuang_tai"],
             r["shen_he_ren"] or "", r["shen_he_shijian"] or "",
             r["ti_jiao_shijian"]]
            for i, r in enumerate(rows, start=1)]
    write_rows(ws, data, start_row=3)
    write_footer(ws, len(data) + 3,
                 ["合计：%d 条记录" % len(rows), "", "", "", "", "",
                  "", "", "", ""])
    set_widths(ws, [6, 30, 10, 26, 14, 24, 10, 10, 18, 18])
    return save_bytes(wb)


def export_canhui(rows):
    wb, ws = new_book("参会台账报表", "参会台账")
    headers = ["序号", "活动", "姓名", "单位", "手机号",
               "签到状态", "签到时间", "核验人", "作废时间"]
    write_title(ws, "商协会活动参会台账表", len(headers))
    write_header(ws, headers, row=2)
    data = [[i, r["huodong_ming_cheng"], r["xing_ming"],
             r["dan_wei"], r["shou_ji_phone"],
             r["qian_dao_zhuang_tai"],
             r["qian_dao_shijian"] or "",
             r["he_xiao_ren"] or "", r["void_time"] or ""]
            for i, r in enumerate(rows, start=1)]
    write_rows(ws, data, start_row=3)
    signed = sum(1 for r in rows
                 if r["qian_dao_zhuang_tai"] == "已签到")
    write_footer(ws, len(data) + 3,
                 ["合计：%d 人，已签到 %d 人" % (len(rows), signed),
                  "", "", "", "", "", "", "", ""])
    set_widths(ws, [6, 30, 10, 26, 14, 10, 18, 10, 18])
    return save_bytes(wb)


def export_fujian(rows):
    wb, ws = new_book("附件清单", "附件清单")
    headers = ["序号", "活动", "文件名", "类型", "大小",
               "上传人", "上传时间"]
    write_title(ws, "商协会活动附件清单", len(headers))
    write_header(ws, headers, row=2)
    from app.common.format import size_text
    data = [[i, r["huodong_ming_cheng"], r["wen_jian_ming"],
             r["lei_xing"], size_text(r["da_xiao"]),
             r["shang_chuan_ren"] or "", r["upload_time"]]
            for i, r in enumerate(rows, start=1)]
    write_rows(ws, data, start_row=3)
    write_footer(ws, len(data) + 3,
                 ["合计：%d 个附件" % len(rows), "", "", "", "", "",
                  ""])
    set_widths(ws, [6, 30, 30, 12, 12, 12, 18])
    return save_bytes(wb)


def export_trend(trend_rows):
    # 报名趋势导出
    wb, ws = new_book("报名趋势", "报名趋势")
    headers = ["月份", "报名数"]
    write_title(ws, "近几个月报名趋势表", len(headers))
    write_header(ws, headers, row=2)
    data = [[r["month"], r["count"]] for r in trend_rows]
    write_rows(ws, data, start_row=3)
    set_widths(ws, [14, 10])
    return save_bytes(wb)


def export_huodong_summary(start="", end=""):
    # 台账报表按活动汇总：场次、报名、签到、通过率
    page = huodong_dao.list_page("", 0, "", start, end, ye=1,
                                 da_xiao=500)
    wb, ws = new_book("活动台账报表", "活动台账报表")
    headers = ["序号", "活动名称", "分类", "开始时间", "结束时间",
               "报名总数", "待审核", "已通过", "已驳回", "已作废",
               "参会人数", "已签到", "签到率"]
    write_title(ws, "商协会活动台账汇总表", len(headers))
    write_header(ws, headers, row=2)
    data = []
    for i, a in enumerate(page["rows"], start=1):
        bao = baoming_dao.count_by_huodong(a["id"])
        qd = canhui_dao.count_by_huodong(a["id"])
        signed = qd.get("已签到", 0)
        total = signed + qd.get("未签到", 0)
        rate = round(signed * 100.0 / total) if total else 0
        data.append([i, a["ming_cheng"],
                     a["fenlei_ming_cheng"] or "未分类",
                     a["kaishi_shijian"], a["jieshu_shijian"],
                     sum(bao.values()), bao.get("待审核", 0),
                     bao.get("通过", 0), bao.get("驳回", 0),
                     bao.get("作废", 0), total, signed,
                     "%d%%" % rate])
    write_rows(ws, data, start_row=3)
    total_bao = sum(r[5] for r in data)
    total_signed = sum(r[11] for r in data)
    write_footer(ws, len(data) + 3,
                 ["合计：%d 场活动，报名 %d 人，签到 %d 人"
                  % (len(data), total_bao, total_signed),
                  "", "", "", "", "", "", "", "", "", "", "", ""])
    set_widths(ws, [6, 32, 14, 17, 17, 9, 9, 9, 9, 9, 9, 9, 8])
    return save_bytes(wb)


def export_search(huodong_id=0, xing_ming="", dan_wei="", shou_ji="",
                  zhuang_tai="", start="", end=""):
    # 检索页按当前条件导出，和页面看到的一致
    rows = baoming_dao.export_rows(huodong_id, zhuang_tai, start, end)
    filtered = []
    for r in rows:
        if xing_ming and xing_ming not in r["xing_ming"]:
            continue
        if dan_wei and dan_wei not in r["dan_wei"]:
            continue
        if shou_ji and shou_ji not in r["shou_ji_phone"]:
            continue
        if huodong_id and r["huodong_id"] != huodong_id:
            continue
        filtered.append(r)
    wb, ws = new_book("报名检索结果", "报名检索")
    headers = ["序号", "活动", "姓名", "单位", "手机号", "邮箱",
               "审核状态", "审核人", "审核意见", "提交时间"]
    write_title(ws, "报名明细检索结果表", len(headers))
    write_header(ws, headers, row=2)
    data = [[i, r["huodong_ming_cheng"], r["xing_ming"],
             r["dan_wei"], r["shou_ji_phone"],
             r["you_xiang"] or "", r["zhuang_tai"],
             r["shen_he_ren"] or "", "", r["ti_jiao_shijian"]]
            for i, r in enumerate(filtered, start=1)]
    write_rows(ws, data, start_row=3)
    write_footer(ws, len(data) + 3,
                 ["共 %d 条记录" % len(filtered), "", "", "", "", "",
                  "", "", "", ""])
    set_widths(ws, [6, 30, 10, 26, 14, 24, 10, 10, 30, 18])
    return save_bytes(wb)
