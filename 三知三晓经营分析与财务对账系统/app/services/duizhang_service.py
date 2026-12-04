from app.services import common_service


def ji_suan_dui_zhang(conn, kaishi, jieshu):
    # 自动对账核心逻辑：订单流水和支付流水按订单配对，算长短款和漏单
    if not kaishi or not jieshu:
        return None
    dingdan_tiao = conn.execute(
        "SELECT id, dingdan_hao, jin_e FROM dingdan "
        "WHERE xiaDan_shijian >= ? AND xiaDan_shijian <= ? "
        "ORDER BY id",
        (kaishi, jieshu),
    ).fetchall()
    zhifu_tiao = conn.execute(
        "SELECT id, dingdan_id, jin_e FROM zhifu_liushui "
        "WHERE zhifu_shijian >= ? AND zhifu_shijian <= ? "
        "AND zhuang_tai = '成功' ORDER BY id",
        (kaishi, jieshu),
    ).fetchall()
    # 一笔订单可能多笔支付，金额先累加
    zhifu_map = {}
    for t in zhifu_tiao:
        dingdan_id = t["dingdan_id"]
        if dingdan_id not in zhifu_map:
            zhifu_map[dingdan_id] = 0
        zhifu_map[dingdan_id] += float(t["jin_e"] or 0)
    chang_kuan = []
    duan_kuan = []
    lou_dan = []
    he_zhang = 0
    for d in dingdan_tiao:
        dingdan_id = d["id"]
        shiying = zhifu_map.get(dingdan_id, 0)
        cha_e = round(float(d["jin_e"]) - shiying, 2)
        if cha_e == 0:
            he_zhang += 1
            continue
        if cha_e > 0:
            # 实收少于订单金额，短款
            duan_kuan.append({
                "lei_xing": "短款",
                "jin_e": cha_e,
                "dingdan_id": dingdan_id,
                "shuo_ming": "订单 " + d["dingdan_hao"]
                            + " 金额 " + str(d["jin_e"])
                            + "，实收 " + str(round(shiying, 2)),
            })
        else:
            # 实收多于订单金额，长款
            chang_kuan.append({
                "lei_xing": "长款",
                "jin_e": -cha_e,
                "dingdan_id": dingdan_id,
                "shuo_ming": "订单 " + d["dingdan_hao"]
                            + " 金额 " + str(d["jin_e"])
                            + "，实收 " + str(round(shiying, 2)),
            })
    # 有支付但订单里找不到的，算漏单
    order_ids = set(d["id"] for d in dingdan_tiao)
    for t in zhifu_tiao:
        if t["dingdan_id"] not in order_ids and t["dingdan_id"] != 0:
            lou_dan.append({
                "dingdan_id": t["dingdan_id"],
                "jin_e": float(t["jin_e"] or 0),
                "shuo_ming": "流水 " + str(t["id"])
                            + " 对应的订单在对账范围内找不到",
            })
    return {
        "he_zhang": he_zhang,
        "chang_kuan": chang_kuan,
        "duan_kuan": duan_kuan,
        "lou_dan": lou_dan,
    }


def dao_duizhang_ming_hao(conn, duizhang_ri_qi):
    # 生成对账单号：DZ + 日期 + 三位序号
    suoyou = conn.execute(
        "SELECT COUNT(*) AS n FROM duizhang"
    ).fetchone()["n"]
    return "DZ" + duizhang_ri_qi.replace("-", "") + \
        str(suoyou + 1).zfill(3)


def shu_ru_duizhang(conn, result, duizhang_ri_qi):
    # 把自动对账结果落成一张对账单和明细
    chang_kuan_hui = common_service.dao_chang_duan_kuan_hui_jia(
        result["chang_kuan"], result["duan_kuan"])
    hao = dao_duizhang_ming_hao(conn, duizhang_ri_qi)
    cur = conn.execute(
        "INSERT INTO duizhang (duizhang_hao, duizhang_ri_qi, "
        "zhuang_tai, chang_kuan_hui_jia, duan_kuan_hui_jia, "
        "lou_dan_shu) VALUES (?,?,?,?,?,?)",
        (hao, duizhang_ri_qi, "待处理", chang_kuan_hui[0],
         chang_kuan_hui[1], len(result["lou_dan"])),
    )
    duizhang_id = cur.lastrowid
    for c in result["chang_kuan"] + result["duan_kuan"]:
        conn.execute(
            "INSERT INTO chang_duan_kuan (duizhang_id, lei_xing, "
            "jin_e, dingdan_id, shuo_ming) VALUES (?,?,?,?,?)",
            (duizhang_id, c["lei_xing"], c["jin_e"], c["dingdan_id"],
             c["shuo_ming"]),
        )
    for l in result["lou_dan"]:
        conn.execute(
            "INSERT INTO lou_dan (duizhang_id, dingdan_id, jin_e, "
            "shuo_ming) VALUES (?,?,?,?)",
            (duizhang_id, l["dingdan_id"], l["jin_e"], l["shuo_ming"]),
        )
    return hao, duizhang_id


def biao_ji_yi_chu_li(conn, duizhang_id):
    # 财务处理完把对账单标成已处理
    hang = conn.execute(
        "SELECT id FROM duizhang WHERE id = ?", (duizhang_id,)
    ).fetchone()
    if not hang:
        return False, "对账单不存在"
    conn.execute(
        "UPDATE duizhang SET zhuang_tai = '已处理' WHERE id = ?",
        (duizhang_id,),
    )
    return True, "对账单已标记为已处理"


def duizhang_hui_zong(conn, kaishi, jieshu):
    # 对账区间汇总：平账数、长短款笔数、漏单数
    result = ji_suan_dui_zhang(conn, kaishi, jieshu)
    if result is None:
        return None
    return {
        "he_zhang": result["he_zhang"],
        "chang_kuan_shu": len(result["chang_kuan"]),
        "duan_kuan_shu": len(result["duan_kuan"]),
        "lou_dan_shu": len(result["lou_dan"]),
        "chang_kuan_jin_e": common_service.dao_lou_dan_jin_e_sum(
            result["chang_kuan"]),
        "duan_kuan_jin_e": common_service.dao_lou_dan_jin_e_sum(
            result["duan_kuan"]),
        "lou_dan_jin_e": common_service.dao_lou_dan_jin_e_sum(
            result["lou_dan"]),
    }
