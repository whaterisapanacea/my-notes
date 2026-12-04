from app.services import common_service


def jian_cha_xiaoqu(ming_cheng, dian_hua):
    # 校区必填项校验：名称、电话不能空
    if not ming_cheng or not ming_cheng.strip():
        return False, "校区名称不能为空"
    if not dian_hua or not dian_hua.strip():
        return False, "联系电话不能为空"
    return True, ""


def jian_cha_kecheng(ming_cheng, dan_jia, zong_ke_shi):
    # 课程必填项校验：名称、单价、总课时
    if not ming_cheng or not ming_cheng.strip():
        return False, "课程名称不能为空"
    try:
        dan_jia = float(dan_jia)
    except (TypeError, ValueError):
        return False, "单价格式不对"
    if dan_jia <= 0:
        return False, "单价必须大于 0"
    try:
        ke_shi = int(zong_ke_shi)
    except (TypeError, ValueError):
        return False, "总课时格式不对"
    if ke_shi <= 0:
        return False, "总课时必须大于 0"
    return True, ""


def jian_cha_qudao(ming_cheng):
    # 渠道名称不能空
    if not ming_cheng or not ming_cheng.strip():
        return False, "渠道名称不能为空"
    return True, ""


def jian_cha_tui_fei(tui_fei_jin_e, yu_yin):
    # 退费金额和原因校验
    try:
        jin_e = float(tui_fei_jin_e)
    except (TypeError, ValueError):
        return False, "退费金额格式不对"
    if jin_e <= 0:
        return False, "退费金额必须大于 0"
    if not yu_yin or not yu_yin.strip():
        return False, "退费原因不能为空"
    return True, ""


def jian_cha_fa_piao(kai_piao_jin_e, shui_lv):
    # 开票金额和税率校验
    try:
        jin_e = float(kai_piao_jin_e)
    except (TypeError, ValueError):
        return False, "开票金额格式不对"
    if jin_e <= 0:
        return False, "开票金额必须大于 0"
    try:
        lv = float(shui_lv)
    except (TypeError, ValueError):
        return False, "税率格式不对"
    if lv < 0 or lv > 1:
        return False, "税率应在 0 到 1 之间"
    return True, ""


def jian_cha_shui_wu(shui_zhong, shui_lv, sheng_xiao_ri_qi):
    # 税务信息校验
    if not shui_zhong or not shui_zhong.strip():
        return False, "税种名称不能为空"
    try:
        lv = float(shui_lv)
    except (TypeError, ValueError):
        return False, "税率格式不对"
    if lv < 0 or lv > 1:
        return False, "税率应在 0 到 1 之间"
    if not sheng_xiao_ri_qi or not sheng_xiao_ri_qi.strip():
        return False, "生效日期不能为空"
    return True, ""


def jian_cha_ri_bao(ri_qi):
    # 日报日期校验
    if not ri_qi or not ri_qi.strip():
        return False, "日报日期不能为空"
    d = common_service.dao_ri_qi(ri_qi)
    if not d:
        return False, "日报日期格式不对，应为 2026-04-18 这样"
    return True, ""


def jian_cha_tui_song(tui_song_shijian, jie_shou_ren):
    # 推送配置校验
    if not tui_song_shijian or not tui_song_shijian.strip():
        return False, "推送时间不能为空"
    if not jie_shou_ren or not jie_shou_ren.strip():
        return False, "接收人不能为空"
    return True, ""


def jian_cha_yu_jing(zhi_biao, deng_ji):
    # 预警记录校验
    if not zhi_biao or not zhi_biao.strip():
        return False, "预警指标不能为空"
    if deng_ji not in ("低", "高"):
        return False, "预警级别只能选低或高"
    return True, ""


def jian_cha_duizhang_ri_qi(ri_qi):
    # 对账日期校验
    if not ri_qi or not ri_qi.strip():
        return False, "对账日期不能为空"
    d = common_service.dao_ri_qi(ri_qi)
    if not d:
        return False, "对账日期格式不对"
    return True, ""


def jian_cha_kaishi_jieshu(kaishi, jieshu):
    # 区间校验：开始日期不能晚于结束日期
    if not kaishi or not jieshu:
        return False, "起止日期都要填"
    d1 = common_service.dao_ri_qi(kaishi)
    d2 = common_service.dao_ri_qi(jieshu)
    if not d1 or not d2:
        return False, "日期格式不对"
    if d1 > d2:
        return False, "开始日期不能晚于结束日期"
    return True, ""


def dao_shi_jian_qu_jian_wen(kaishi, jieshu):
    # 把起止日期拼成区间文案，如 2026-03-01~2026-04-30
    if kaishi and jieshu:
        return kaishi + "~" + jieshu
    if kaishi:
        return kaishi + "起"
    return "全部"
