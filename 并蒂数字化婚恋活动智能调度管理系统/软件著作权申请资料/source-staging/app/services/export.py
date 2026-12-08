# -*- coding: utf-8 -*-
"""导出的业务组装：查询结果转成 CSV 文本返回。"""
from app.dao import export as export_dao


def bao_ming_csv(conn, kai_shi="", jie_shu=""):
    """报名台账导出为 CSV 文本。"""
    rows = export_dao.bao_ming_csv(conn, kai_shi, jie_shu)
    header = ["姓名", "性别", "年龄", "手机号", "职业", "城市",
              "征婚要求", "报名时间", "审核状态", "报名专场", "报名活动"]
    lines = [",".join(header)]
    shen_he_map = {"daishenhe": "待审核", "tongguo": "已通过",
                   "jujue": "已拒绝"}
    for r in rows:
        cells = [
            r["xing_ming"], r["xing_bie"], r["nian_ling"], r["dian_hua"],
            r["zhi_ye"], r["cheng_shi"], r["yao_qiu"],
            r["bao_ming_shijian"],
            shen_he_map.get(r["shen_he"], r["shen_he"]),
            r["zhuan_chao"] or "", r["huo_dong"] or "",
        ]
        lines.append(",".join("" if c is None else str(c) for c in cells))
    return "\n".join(lines)


def qian_dao_csv(conn, kai_shi="", jie_shu=""):
    """签到台账导出为 CSV 文本。"""
    rows = export_dao.qian_dao_csv(conn, kai_shi, jie_shu)
    header = ["签到编号", "姓名", "性别", "手机号", "签到时间",
              "签到方式", "签到状态", "所属活动"]
    lines = [",".join(header)]
    zhuang_tai_map = {"yi_qiandao": "已签到", "yi_quxiao": "已撤销"}
    for r in rows:
        cells = [
            r["bian_hao"], r["xing_ming"], r["xing_bie"], r["dian_hua"],
            r["qian_dao_shijian"], r["fang_shi"],
            zhuang_tai_map.get(r["zhuang_tai"], r["zhuang_tai"]),
            r["huo_dong"] or "",
        ]
        lines.append(",".join("" if c is None else str(c) for c in cells))
    return "\n".join(lines)
