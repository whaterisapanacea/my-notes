from app.services import common_service


ZHI_BIAO_YU_ZHI = {
    # 每类指标的预警阈值，扫描时按这份判定
    "zhuan_hua": {"yu_zhi": 8.0, "deng_ji": "低", "lei_xing": "转化率"},
    "tui_fei": {"yu_zhi": 500, "deng_ji": "高", "lei_xing": "退费金额"},
    "ke_xiao": {"yu_zhi": 1600, "deng_ji": "低", "lei_xing": "课消进度"},
}


def paiban_yu_jing(conn, kaishi, jieshu):
    # 扫一遍看板数据：转化率低于 8%、退费超 500、课消进度不足就出预警
    if not kaishi or not jieshu:
        return None
    yu_jing_list = []
    for lei_xing, cfg in ZHI_BIAO_YU_ZHI.items():
        rows = conn.execute(
            "SELECT zhou_qi, xiaoqu_id, zhi_zhi FROM kanban_data "
            "WHERE zhi_biao_lei_xing = ? "
            "AND zhou_qi >= ? AND zhou_qi <= ?",
            (lei_xing, kaishi, jieshu),
        ).fetchall()
        for t in rows:
            zhi_zhi = float(t["zhi_zhi"] or 0)
            if zhi_zhi > 0 and zhi_zhi < cfg["yu_zhi"]:
                yu_jing_list.append({
                    "zhi_biao": cfg["lei_xing"],
                    "yujing_deng_ji": cfg["deng_ji"],
                    "shi_ji_zhi": zhi_zhi,
                    "yu_zhi": cfg["yu_zhi"],
                    "shuo_ming": t["zhou_qi"] + " " + cfg["lei_xing"]
                            + " 只有 " + str(zhi_zhi)
                            + "，低于阈值 " + str(cfg["yu_zhi"]),
                })
            elif zhi_zhi > cfg["yu_zhi"] and cfg["deng_ji"] == "高":
                    yu_jing_list.append({
                        "zhi_biao": cfg["lei_xing"],
                        "yujing_deng_ji": cfg["deng_ji"],
                        "shi_ji_zhi": zhi_zhi,
                        "yu_zhi": cfg["yu_zhi"],
                        "shuo_ming": t["zhou_qi"] + " " + cfg["lei_xing"]
                                    + " 达到 " + str(zhi_zhi)
                                    + "，超过阈值 " + str(cfg["yu_zhi"]),
                    })
    # 长短款预警
    dz = conn.execute(
        "SELECT duizhang_ri_qi, chang_kuan_hui_jia, "
        "duan_kuan_hui_jia FROM duizhang "
        "WHERE duizhang_ri_qi >= ? AND duizhang_ri_qi <= ?",
        (kaishi, jieshu),
    ).fetchall()
    for t in dz:
        if float(t["chang_kuan_hui_jia"] or 0) > 0 or \
                float(t["duan_kuan_hui_jia"] or 0) > 0:
            yu_jing_list.append({
                "zhi_biao": "长短款",
                "yujing_deng_ji": "高",
                "shi_ji_zhi": float(t["chang_kuan_hui_jia"] or 0)
                              + float(t["duan_kuan_hui_jia"] or 0),
                "yu_zhi": 0,
                "shuo_ming": t["duizhang_ri_qi"] + " 有对账单存在长短款",
            })
    return yu_jing_list


def dao_yu_jing_hao(conn, ri_qi):
    # 生成预警号：YJ + 日期 + 三位序号
    suoyou = conn.execute(
        "SELECT COUNT(*) AS n FROM yujing"
    ).fetchone()["n"]
    return "YJ" + ri_qi.replace("-", "") + str(suoyou + 1).zfill(3)


def shu_ru_yu_jing(conn, yu_jing_list, ri_qi):
    # 把扫描出的预警逐条落库
    saved = 0
    for item in yu_jing_list:
        hao = "YJ" + ri_qi.replace("-", "") + \
            str(conn.execute(
                "SELECT COUNT(*) AS n FROM yujing"
            ).fetchone()["n"] + saved + 1).zfill(3)
        conn.execute(
            "INSERT INTO yujing (yujing_hao, zhi_biao, yujing_deng_ji, "
            "shi_ji_zhi, yu_zhi, fa_xian_shijian, zhuang_tai) "
            "VALUES (?,?,?,?,?,?,?)",
            (hao, item["zhi_biao"], item["yujing_deng_ji"],
             item["shi_ji_zhi"], item["yu_zhi"], ri_qi, "未处理"),
        )
        saved += 1
    return saved


def yu_jing_hui_zong(conn, kaishi, jieshu):
    # 预警区间汇总：低级别、高级别各多少条
    if not kaishi or not jieshu:
        return None
    rows = conn.execute(
        "SELECT yujing_deng_ji, COUNT(*) AS shu "
        "FROM yujing "
        "WHERE fa_xian_shijian >= ? AND fa_xian_shijian <= ? "
        "GROUP BY yujing_deng_ji",
        (kaishi, jieshu),
    ).fetchall()
    di = 0
    gao = 0
    wei_chu_li = 0
    for r in rows:
        if r["yujing_deng_ji"] == "低":
            di = r["shu"]
        elif r["yujing_deng_ji"] == "高":
            gao = r["shu"]
    wei_chu_li = conn.execute(
        "SELECT COUNT(*) AS n FROM yujing "
        "WHERE fa_xian_shijian >= ? AND fa_xian_shijian <= ? "
        "AND zhuang_tai = '未处理'",
        (kaishi, jieshu),
    ).fetchone()["n"]
    return {"di_ji": di, "gao_ji": gao, "wei_chu_li": wei_chu_li}
