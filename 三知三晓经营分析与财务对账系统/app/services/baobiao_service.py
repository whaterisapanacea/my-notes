from app.services import common_service


BAOBIAO_LEI_XING = {
    "ying_shou": "营收明细表",
    "ke_xiao": "课消统计表",
    "zhifu": "支付流水表",
    "dingdan": "订单流水表",
    "chae": "差额核对表",
}


def dao_baobiao_lei_xing_ming(lei_xing):
    # 报表类型编码转中文
    return BAOBIAO_LEI_XING.get(lei_xing, lei_xing)


def dao_wenjian_ming(lei_xing, kaishi):
    # 导出文件名：报表名 + 日期，日期取不到就用 all
    ming = BAOBIAO_LEI_XING.get(lei_xing, "报表")
    ri_qi = common_service.dao_ri_qi_wenjian_ming(kaishi)
    return ming + "_" + ri_qi + ".csv"


def dao_csv_shui_jian(kaishi, jieshu):
    # 导出记录里的统计区间文案
    if kaishi and jieshu:
        return kaishi + "~" + jieshu
    if kaishi:
        return kaishi + "起"
    return "全部"


def dao_ying_shou_rows(conn, kaishi, jieshu):
    # 营收明细：日期、校区、营收额、订单数
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND zhou_qi >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhou_qi <= ?"
        canshu.append(jieshu)
    raw = conn.execute(
        "SELECT zhou_qi, xiaoqu_id, zhi_zhi, shu_liang "
        "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
        "ORDER BY zhou_qi",
        canshu,
    ).fetchall()
    return [[r["zhou_qi"],
             common_service.dao_xiaoqu_ming_ci(conn, r["xiaoqu_id"]),
             common_service.huan_suan_lv(r["zhi_zhi"]),
             r["shu_liang"]] for r in raw]


def dao_ke_xiao_rows(conn, kaishi, jieshu):
    # 课消统计：日期、校区、课程、课消金额、课消课时
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND zhou_qi >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhou_qi <= ?"
        canshu.append(jieshu)
    raw = conn.execute(
        "SELECT zhou_qi, xiaoqu_id, kecheng_id, zhi_zhi, shu_liang "
        "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
        "ORDER BY zhou_qi",
        canshu,
    ).fetchall()
    return [[r["zhou_qi"],
             common_service.dao_xiaoqu_ming_ci(conn, r["xiaoqu_id"]),
             common_service.dao_kecheng_ming_ci(conn, r["kecheng_id"]),
             common_service.huan_suan_lv(r["zhi_zhi"]),
             r["shu_liang"]] for r in raw]


def dao_zhifu_rows(conn, kaishi, jieshu):
    # 支付流水：流水号、订单号、支付方式、金额、支付时间
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND zhifu_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND zhifu_shijian <= ?"
        canshu.append(jieshu)
    raw = conn.execute(
        "SELECT liushui_hao, dingdan_id, zhifu_fangshi, "
        "jin_e, zhifu_shijian FROM (SELECT * FROM zhifu_liushui"
        + tiaojian + ") ORDER BY zhifu_shijian",
        canshu,
    ).fetchall()
    out = []
    for r in raw:
        dingdan_hao = common_service.dao_dingdan_hao(conn, r["dingdan_id"])
        out.append([r["liushui_hao"], dingdan_hao, r["zhifu_fangshi"],
                    common_service.huan_suan_lv(r["jin_e"]),
                    r["zhifu_shijian"]])
    return out


def dao_dingdan_rows(conn, kaishi, jieshu, xiaoqu_id):
    # 订单流水：订单号、学员、校区、课程、金额、下单时间
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND xiaDan_shijian >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND xiaDan_shijian <= ?"
        canshu.append(jieshu)
    if xiaoqu_id:
        tiaojian += " AND xiaoqu_id = ?"
        canshu.append(xiaoqu_id)
    raw = conn.execute(
        "SELECT dingdan_hao, xueyuan, xiaoqu_id, kecheng_id, "
        "jin_e, xiaDan_shijian FROM (SELECT * FROM dingdan"
        + tiaojian + ") ORDER BY xiaDan_shijian",
        canshu,
    ).fetchall()
    return [[r["dingdan_hao"], r["xueyuan"],
             common_service.dao_xiaoqu_ming_ci(conn, r["xiaoqu_id"]),
             common_service.dao_kecheng_ming_ci(conn, r["kecheng_id"]),
             common_service.huan_suan_lv(r["jin_e"]),
             r["xiaDan_shijian"]] for r in raw]


def dao_chae_rows(conn, kaishi, jieshu):
    # 差额核对表：核对号、订单号、实收、课消、差额、状态
    tiaojian = " WHERE 1=1"
    canshu = []
    if kaishi:
        tiaojian += " AND he_xiao_ri_qi >= ?"
        canshu.append(kaishi)
    if jieshu:
        tiaojian += " AND he_xiao_ri_qi <= ?"
        canshu.append(jieshu)
    neibu = ("SELECT c.*, d.dingdan_hao FROM cha_e c "
             "LEFT JOIN dingdan d ON c.dingdan_id = d.id")
    raw = conn.execute(
        "SELECT cha_e_hao, dingdan_hao, shi_shou, ke_xiao, "
        "cha_e, zhuang_tai FROM (" + neibu + tiaojian + ")",
        canshu,
    ).fetchall()
    return [list(r) for r in raw]


def dao_baobiao_tou(lei_xing):
    # 每类报表的表头
    return {
        "ying_shou": ["日期", "校区", "营收额", "订单数"],
        "ke_xiao": ["日期", "校区", "课程", "课消金额", "课消课时"],
        "zhifu": ["流水号", "订单号", "支付方式", "金额", "支付时间"],
        "dingdan": ["订单号", "学员", "校区", "课程", "金额", "下单时间"],
        "chae": ["核对号", "订单号", "实收", "课消", "差额", "状态"],
    }[lei_xing]
