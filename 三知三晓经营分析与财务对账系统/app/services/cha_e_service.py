from app.services import common_service


def ji_suan_cha_e(conn, kaishi, jieshu):
    # 实收与课消差额核对：订单实收和课消数据对比
    if not kaishi or not jieshu:
        return None
    dingdan_tiao = conn.execute(
        "SELECT id, dingdan_hao, jin_e FROM dingdan "
        "WHERE xiaDan_shijian >= ? AND xiaDan_shijian <= ? "
        "ORDER BY id",
        (kaishi, jieshu),
    ).fetchall()
    ke_xiao_tiao = conn.execute(
        "SELECT dingdan_id FROM kanban_data "
        "WHERE zhi_biao_lei_xing = 'ke_xiao' "
        "AND zhou_qi >= ? AND zhou_qi <= ?",
        (kaishi, jieshu),
    ).fetchall()
    ke_xiao_ids = set(t["dingdan_id"] for t in ke_xiao_tiao
                      if t["dingdan_id"])
    cha_e_list = []
    for d in dingdan_tiao:
        shi_shou = float(d["jin_e"] or 0)
        ke_xiao = 0
        if d["id"] in ke_xiao_ids:
            row = conn.execute(
                "SELECT SUM(zhi_zhi) AS s FROM kanban_data "
                "WHERE zhi_biao_lei_xing = 'ke_xiao' "
                "AND dingdan_id = ?",
                (d["id"],),
            ).fetchone()
            ke_xiao = float(row["s"] or 0)
        cha_e = round(shi_shou - ke_xiao, 2)
        # 课消不到实收的 95% 就算差额偏大
        if ke_xiao > 0 and cha_e > shi_shou * 0.05:
            zhuang_tai = "差额偏大"
        elif cha_e == 0:
            zhuang_tai = "一致"
        else:
            zhuang_tai = "正常"
        cha_e_list.append({
            "dingdan_id": d["id"],
            "dingdan_hao": d["dingdan_hao"],
            "shi_shou": common_service.huan_suan_lv(shi_shou),
            "ke_xiao": common_service.huan_suan_lv(ke_xiao),
            "cha_e": cha_e,
            "zhuang_tai": zhuang_tai,
        })
    return cha_e_list


def shu_ru_cha_e(conn, cha_e_list, he_xiao_ri_qi):
    # 把差额核对结果落成核对记录
    import datetime
    ri_qi = datetime.date.today().strftime("%Y-%m-%d")
    suoyou = conn.execute(
        "SELECT COUNT(*) AS n FROM cha_e"
    ).fetchone()["n"]
    saved = 0
    for item in cha_e_list:
        hao = "CE" + ri_qi.replace("-", "") + \
            str(suoyou + saved + 1).zfill(3)
        conn.execute(
            "INSERT INTO cha_e (cha_e_hao, dingdan_id, shi_shou, "
            "ke_xiao, cha_e, he_xiao_ri_qi, zhuang_tai) "
            "VALUES (?,?,?,?,?,?,?)",
            (hao, item["dingdan_id"], item["shi_shou"],
             item["ke_xiao"], item["cha_e"], he_xiao_ri_qi,
             item["zhuang_tai"]),
        )
        saved += 1
    return saved


def cha_e_hui_zong(conn, kaishi, jieshu):
    # 差额核对汇总：差额偏大、一致、正常的各多少条
    rows = ji_suan_cha_e(conn, kaishi, jieshu)
    if rows is None:
        return None
    da_bi = 0
    yi_zhi = 0
    zheng_chang = 0
    zong_cha_e = 0
    for r in rows:
        zong_cha_e += float(r["cha_e"] or 0)
        if r["zhuang_tai"] == "差额偏大":
            da_bi += 1
        elif r["zhuang_tai"] == "一致":
            yi_zhi += 1
        else:
            zheng_chang += 1
    return {
        "zong_shu": len(rows),
        "da_bi_shu": da_bi,
        "yi_zhi_shu": yi_zhi,
        "zheng_chang_shu": zheng_chang,
        "zong_cha_e": round(zong_cha_e, 2),
    }
