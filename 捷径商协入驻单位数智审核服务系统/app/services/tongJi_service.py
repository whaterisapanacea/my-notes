"""统计看板：入驻总数、本月新增、行业/地域/类型/状态分布、月度趋势、通过率。"""

from app.dao import dangAn_dao, dengji_dao, riZhi_dao, shenHe_dao
from app.db import get_conn


def kanBan(user: dict, qiuJi: str = "quanBu") -> dict:
    """qiuJi：本月 / 本季 / 全部，影响「新增」统计口径。"""
    zongShu = dangAn_dao.count_all()
    benyue = dangAn_dao.count_this_month()

    if qiuJi == "benyue":
        xinZeng = benyue
    elif qiuJi == "benji":
        xinZeng = dangAn_dao.count_this_quarter()
    else:
        xinZeng = zongShu

    hangYe = dangAn_dao.count_by_hangYe()
    diFang = dangAn_dao.count_by_diFang()
    leixing = dangAn_dao.count_by_leixing()
    zhuangTai = dangAn_dao.count_by_zhuangTai()
    # 申请维度分布：待办、审核中、已通过、已驳回的在办结构
    dengjiZhuangTai = dengji_dao.count_by_zhuangTai()
    reviewerWork = shenHe_dao.count_by_reviewer()
    jinriShenHe = shenHe_dao.count_today_shenHe()
    passed = shenHe_dao.count_passed()
    boHui = shenHe_dao.count_boHui()
    daiBan = len(shenHe_dao.daiBan_list(user["id"],
                                        user["jiaoSe"] == "admin"))
    jinriRiZhi = riZhi_dao.count_today()
    yueDu = dangAn_dao.count_by_month(6)

    # 通过率：已出结果的申请里通过的比例，没有结果时为 0
    jieGuoLei = passed + boHui
    tongGuoLv = round(passed / jieGuoLei * 100, 1) if jieGuoLei > 0 else 0

    # 申请维度补充：本月新提交、今日提交、申请状态分布
    import datetime
    now = datetime.datetime.now()
    dengjiBenYue = _count_dengji_month(f"{now.year}-{now.month:02d}")
    dengjiJinRi = dengji_dao.count_today()
    caiLiaoRate = shenHe_dao.count_material_rate()

    return {
        "zongShu": zongShu,
        "xinZeng": xinZeng,
        "benyueXinZeng": benyue,
        "daiBan": daiBan,
        "jinriRiZhi": jinriRiZhi,
        "tongGuoLv": tongGuoLv,
        "dengjiBenYue": dengjiBenYue,
        "dengjiJinRi": dengjiJinRi,
        "dengjiZhuangTai": dengjiZhuangTai,
        "caiLiaoRate": caiLiaoRate,
        "jinriShenHe": jinriShenHe,
        "reviewerWork": reviewerWork,
        "hangYe": hangYe,
        "diFang": diFang,
        "leixing": leixing,
        "zhuangTai": zhuangTai,
        "yueDu": yueDu,
    }


def _count_dengji_month(key: str) -> int:
    """某月提交的申请数，趋势用。"""
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM dengji_dan "
            "WHERE substr(tiJiaoShiJian, 1, 7) = ?",
            (key,),
        ).fetchone()
        return row["c"]
    finally:
        conn.close()
