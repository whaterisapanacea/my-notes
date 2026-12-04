def jiao_fei_yan_shou(jin_e, shui_lv):
    # 含税金额换算：不含税价 = 含税价 / (1 + 税率)
    if jin_e <= 0:
        return 0
    return round(jin_e / (1 + shui_lv), 2)


def bu_han_shui_jin_e(kai_piao_jin_e, shui_lv):
    # 开票金额拆成不含税价和税额
    if kai_piao_jin_e <= 0:
        return 0, 0
    bu_han = round(kai_piao_jin_e / (1 + shui_lv), 2)
    shui_e = round(kai_piao_jin_e - bu_han, 2)
    return bu_han, shui_e


def shu_ji_fa_piao(kai_piao_jin_e, shui_lv):
    # 按税务表的税率算税额，找不到税率就用 6%
    return round(kai_piao_jin_e * shui_lv, 2)


def huan_suan_lv(value, digits=2):
    # 金额统一保留两位小数，避免列表里出现一长串
    if value is None:
        return 0
    return round(float(value), digits)


def bian_hua_lv(shi_ji, yu_zhi):
    # 实际值相对阈值的变化幅度，预警展示用
    if not yu_zhi:
        return 0
    return round((float(shi_ji) - float(yu_zhi)) / float(yu_zhi) * 100, 1)


def dao_ri_qi(ri_qi_str):
    # 把 2026-04-18 这类字符串转成可比较的日期对象
    import datetime
    try:
        return datetime.datetime.strptime(ri_qi_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def zhou_qi_fen_lei(zhou_qi_str):
    # 把日期归到周（周一为一周起点），周报汇总用
    d = dao_ri_qi(zhou_qi_str)
    if not d:
        return ""
    # 周一=0，周日=6
    k = d.weekday()
    # 回退到本周周一
    zhou_yi = d - __import__("datetime").timedelta(days=k)
    return zhou_yi.strftime("%Y-%m-%d")


def yue_fen_lei(zhou_qi_str):
    # 把日期归到月份，月报汇总用
    d = dao_ri_qi(zhou_qi_str)
    if not d:
        return ""
    return d.strftime("%Y-%m")


def dao_zhi_biao_ming(lei_xing):
    # 指标编码转中文名，看板接口共用
    return {
        "ying_shou": "营收",
        "ke_xiao": "课消",
        "dao_fang": "到访",
        "zhuan_hua": "转化",
        "xu_fei": "续费",
        "tui_fei": "退费",
    }.get(lei_xing, lei_xing)


def dao_yu_jing_deng_ji_ming(lei_xing):
    # 预警级别编码转中文
    return {"di": "低", "gao": "高"}.get(lei_xing, lei_xing)


def dao_zhuang_tai_ming(zhuang_tai):
    # 状态编码转中文，列表展示统一用
    return {
        "yi_ti_jiao": "已提交",
        "dai_shen_pi": "待审批",
        "yi_pi_zhun": "已批准",
        "yi_bo_hui": "已驳回",
        "yi_kai_piao": "已开票",
        "wei_kai_piao": "未开票",
        "yi_tui_song": "已推送",
        "wei_tui_song": "未推送",
        "yi_chu_li": "已处理",
        "wei_chu_li": "未处理",
        "dai_chu_li": "待处理",
        "yi_he_xiao": "已核对",
        "dai_he_xiao": "待核对",
    }.get(zhuang_tai, zhuang_tai)


def dao_xiaoqu_ming_ci(conn, xiaoqu_id):
    if not xiaoqu_id:
        return "全部校区"
    row = conn.execute(
        "SELECT ming_cheng FROM xiaoqu WHERE id = ?", (xiaoqu_id,)
    ).fetchone()
    return row["ming_cheng"] if row else "未知校区"


def dao_kecheng_ming_ci(conn, kecheng_id):
    if not kecheng_id:
        return "全部课程"
    row = conn.execute(
        "SELECT ming_cheng FROM kecheng WHERE id = ?", (kecheng_id,)
    ).fetchone()
    return row["ming_cheng"] if row else "未知课程"


def dao_qudao_ming_ci(conn, qudao_id):
    if not qudao_id:
        return "全部渠道"
    row = conn.execute(
        "SELECT ming_cheng FROM qudao WHERE id = ?", (qudao_id,)
    ).fetchone()
    return row["ming_cheng"] if row else "未知渠道"


def dao_dingdan_hao(conn, dingdan_id):
    if not dingdan_id:
        return ""
    row = conn.execute(
        "SELECT dingdan_hao FROM dingdan WHERE id = ?", (dingdan_id,)
    ).fetchone()
    return row["dingdan_hao"] if row else ""


def dao_xueyuan_ming(conn, dingdan_id):
    if not dingdan_id:
        return ""
    row = conn.execute(
        "SELECT xueyuan FROM dingdan WHERE id = ?", (dingdan_id,)
    ).fetchone()
    return row["xueyuan"] if row else ""


def dao_shui_lv_display(shui_lv):
    # 税率 0.06 显示成 6%，列表和导出统一用这个
    if shui_lv is None:
        return ""
    return "{:.0%}".format(float(shui_lv))


def dao_ri_qi_wenjian_ming(ri_qi_str):
    # 报表文件名里的日期部分，2026-04-18 -> 20260418
    d = dao_ri_qi(ri_qi_str)
    if not d:
        return "all"
    return d.strftime("%Y%m%d")


def dao_lou_dan_jin_e_sum(rows):
    # 漏单金额合计，对账单汇总用
    total = 0
    for r in rows:
        total += float(r["jin_e"] or 0)
    return round(total, 2)


def dao_chang_duan_kuan_hui_jia(chang_rows, duan_rows):
    # 长短款各自合计，对账单头部的数字用
    chang = round(sum(float(r["jin_e"] or 0) for r in chang_rows), 2)
    duan = round(sum(float(r["jin_e"] or 0) for r in duan_rows), 2)
    return chang, duan
