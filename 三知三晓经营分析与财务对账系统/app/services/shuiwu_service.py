from app.services import common_service


def dao_shui_zhong_canshu(shui_zhong, shui_lv, shi_yong_fan_wei,
                         sheng_xiao_ri_qi):
    # 税务信息录入前的参数校验
    if not shui_zhong or not shui_zhong.strip():
        return False, "税种名称不能为空"
    if not sheng_xiao_ri_qi or not sheng_xiao_ri_qi.strip():
        return False, "生效日期不能为空"
    ok, msg = _shui_lv_check(shui_lv)
    if not ok:
        return False, msg
    return True, ""


def _shui_lv_check(shui_lv):
    # 税率范围校验：0 到 1 之间
    try:
        v = float(shui_lv)
    except (TypeError, ValueError):
        return False, "税率格式不对"
    if v < 0 or v > 1:
        return False, "税率应在 0 到 1 之间"
    return True, ""


def su_shui_e(kai_piao_jin_e, shui_zhong, conn):
    # 按税务表里的税率算税额，税种找不到就用 6%
    row = conn.execute(
        "SELECT shui_lv FROM shuiwu WHERE shui_zhong = ?",
        (shui_zhong,),
    ).fetchone()
    shui_lv = row["shui_lv"] if row else 0.06
    return round(float(kai_piao_jin_e) * float(shui_lv or 0), 2)


def shui_wu_hui_zong(conn):
    # 税务信息汇总：税种数、平均税率
    shu = conn.execute(
        "SELECT COUNT(*) AS n FROM shuiwu"
    ).fetchone()["n"]
    ping = conn.execute(
        "SELECT AVG(shui_lv) AS s FROM shuiwu"
    ).fetchone()["s"]
    return {
        "shui_zhong_shu": shu,
        "平均税率": common_service.dao_shui_lv_display(
            ping if ping else 0),
    }


def shui_lv_sui_shu(conn, shui_zhong):
    # 按税种查适用范围，找不到返回空串
    row = conn.execute(
        "SELECT shi_yong_fan_wei FROM shuiwu WHERE shui_zhong = ?",
        (shui_zhong,),
    ).fetchone()
    return row["shi_yong_fan_wei"] if row else ""
