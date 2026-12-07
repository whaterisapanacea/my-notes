"""台账导出：档案库筛选结果生成 CSV，Excel 直接打开不乱码。"""

import csv
import io
from typing import List


TAI_ZHANG_HEADER = [
    "档案编号", "单位名称", "统一社会信用代码", "主体类型", "行业",
    "归属地", "联系人", "联系电话", "邮箱", "单位简介",
    "入驻状态", "归档时间",
]


def build_csv(rows: List[dict]) -> str:
    buf = io.StringIO()
    # utf-8-sig 带 BOM，Excel 双击打开中文不乱码
    writer = csv.writer(buf, lineterminator="\r\n")
    writer.writerow(TAI_ZHANG_HEADER)
    for r in rows:
        writer.writerow([
            r.get("dangAnBianHao", ""),
            r.get("danWeiMingCheng", ""),
            r.get("tongYiSheHuiXinYongDaiMa", ""),
            r.get("zhuTiLeiXing", ""),
            r.get("hangYe", ""),
            r.get("guiShuDi", ""),
            r.get("lianXiRen", ""),
            r.get("lianXiDianHua", ""),
            r.get("youXiang", "") or "",
            r.get("danWeiJieShao", "") or "",
            r.get("zhuangTai", ""),
            r.get("guiDangShiJian", ""),
        ])
    return buf.getvalue()
