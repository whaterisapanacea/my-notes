"""台账导出：档案库按筛选条件输出 CSV，附按行业小计。"""

import csv
import io
from typing import List

from app.common.pagination import norm_date_range, norm_text
from app.common.export import build_csv
from app.dao import dangAn_dao


class BizError(Exception):
    def __init__(self, msg: str):
        self.msg = msg


def export_summary(rows: List[dict]) -> str:
    """台账按行业小计的汇总段，导出行数多时给管理员快速看分布。"""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\r\n")
    writer.writerow(["", "", "", "行业", "", "", "", "", "", "", "", ""])
    counts = {}
    for r in rows:
        key = r.get("hangYe") or "未标记"
        counts[key] = counts.get(key, 0) + 1
    writer.writerow(["按行业小计", "", "", "行业", "", "", "", "",
                     "", "", "", "数量"])
    for key, value in sorted(counts.items(),
                             key=lambda x: -x[1]):
        writer.writerow(["", "", "", key, "", "", "", "", "", "", "",
                          value])
    return buf.getvalue()


def dao_chu(params: dict) -> str:
    kaishi, jieshu = norm_date_range(params.get("kaishi", ""),
                                     params.get("jieshu", ""))
    rows = dangAn_dao.all_for_export(
        mingCheng=norm_text(params.get("mingCheng", ""), 60),
        daima=norm_text(params.get("daima", ""), 18),
        leixing=params.get("leixing", ""),
        hangYe=params.get("hangYe", ""),
        diFang=params.get("diFang", ""),
        zhuangTai=params.get("zhuangTai", ""),
        kaishi=kaishi,
        jieshu=jieshu,
    )
    if not rows:
        raise BizError("没有符合条件的档案可导出")
    return build_csv(rows) + export_summary(rows)
