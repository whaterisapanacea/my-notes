"""批量导入与导出：入驻申请按 CSV 批量导入，列表按条件导出。"""

import csv
import io
from typing import List

from app.common.bianHao import gen_danHao, now_str
from app.common.validate import (check_email, check_name, check_phone,
                                 check_uscc)
from app.dao import dengji_dao, riZhi_dao
from app.services.dengji_service import _check_in_dictionaries, BizError

# 导入模板表头，与前端下载的模板一致
DAORU_HEADER = ["单位名称", "信用代码", "主体类型", "行业", "归属地",
                "联系人", "联系电话", "邮箱", "单位简介"]


def download_daoru_moban() -> str:
    """空白导入模板，管理员发给申请单位填写。"""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\r\n")
    writer.writerow(DAORU_HEADER)
    return buf.getvalue()


def import_from_csv(user: dict, text: str) -> dict:
    """逐行解析导入的 CSV，合法行成单，非法行收集错误，最后统一汇报。"""
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or "单位名称" not in reader.fieldnames:
        raise BizError("模板不对，请先下载导入模板再填")

    success = 0
    errors = []
    danHaoList = []
    for lineno, row in enumerate(reader, start=2):
        try:
            data = _row_to_data(row)
            result = _submit_one(user, data)
            success += 1
            danHaoList.append(result["danHao"])
        except BizError as e:
            errors.append(f"第 {lineno} 行：{e.msg}")
        except ValueError as e:
            errors.append(f"第 {lineno} 行：{e}")

    riZhi_dao.add("daoru", user["xingMing"], user["id"], "",
                  f"批量导入申请：成功 {success} 条，失败 {len(errors)} 条",
                  now_str())
    return {"success": success, "failed": len(errors),
            "danHaoList": danHaoList, "errors": errors}


def _row_to_data(row: dict) -> dict:
    """把模板行转成提交参数，交给统一的校验。"""
    leixing = (row.get("主体类型") or "").strip()
    if leixing == "企业":
        leixing = "qiYe"
    elif leixing == "机构":
        leixing = "jiGou"
    else:
        raise ValueError("主体类型只能填企业/机构")
    return {
        "danWeiMingCheng": (row.get("单位名称") or "").strip(),
        "tongYiSheHuiXinYongDaiMa": (row.get("信用代码") or "").strip(),
        "zhuTiLeiXing": leixing,
        "hangYe": (row.get("行业") or "").strip(),
        "guiShuDi": (row.get("归属地") or "").strip(),
        "lianXiRen": (row.get("联系人") or "").strip(),
        "lianXiDianHua": (row.get("联系电话") or "").strip(),
        "youXiang": (row.get("邮箱") or "").strip(),
        "danWeiJieShao": (row.get("单位简介") or "").strip(),
    }


def _submit_one(user: dict, data: dict) -> dict:
    """单行提交，复用 tian_jia 的校验与查重。"""
    from app.services.dengji_service import tian_jia
    return tian_jia(user, data)


def export_list(user: dict, params: dict) -> str:
    """按筛选条件导出申请列表 CSV，Excel 打开不乱码。"""
    from app.common.pagination import norm_page
    from app.common.export import build_csv
    ye, da_xiao = norm_page(999, 999)  # 导出不带分页，取全量
    data = dict(params)
    data["ye"] = ye
    data["da_xiao"] = da_xiao
    if user["jiaoSe"] == "applicant":
        data["suoshuYongHu"] = user["xingMing"]
    rows = dengji_dao.list_dengji(**data)
    header = ["申请单号", "单位名称", "信用代码", "主体类型", "行业",
             "归属地", "联系人", "联系电话", "填报状态", "申请状态",
             "提交人", "提交时间"]
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\r\n")
    writer.writerow(header)
    leixingMap = {"qiYe": "企业", "jiGou": "机构"}
    for r in rows["list"]:
        writer.writerow([
            r["danHao"], r["danWeiMingCheng"],
            r["tongYiSheHuiXinYongDaiMa"],
            leixingMap.get(r["zhuTiLeiXing"], r["zhuTiLeiXing"]),
            r["hangYe"], r["guiShuDi"], r["lianXiRen"],
            r["lianXiDianHua"],
            ("已填报" if r["tianBaoZhuangTai"] == "yiTianBao"
             else "未填报"),
            r["zhuangTai"], r["tiJiaoRen"], r["tiJiaoShiJian"],
        ])
    return buf.getvalue()
