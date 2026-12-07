"""申请单字段级修改留痕：改了哪些字段、旧值新值都记下来。"""

from typing import List, Optional

from app.db import get_conn


def add(dengji_id: int, ziDuan: str, jiuZhi: str, xinZhi: str,
        bianGengRen: str, bianGengShiJian: str) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO dengji_bianGeng_riZhi (dengjiId, ziDuan, "
            "jiuZhi, xinZhi, bianGengRen, bianGengShiJian) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (dengji_id, ziDuan, jiuZhi, xinZhi, bianGengRen,
             bianGengShiJian),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_by_dengji(dengji_id: int) -> List[dict]:
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM dengji_bianGeng_riZhi "
            "WHERE dengjiId = ? ORDER BY id", (dengji_id,)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


# 申请单上可留痕的字段：列名 -> 中文名，和表单对得上
ZI_DUAN_NAME = {
    "danWeiMingCheng": "单位名称",
    "tongYiSheHuiXinYongDaiMa": "信用代码",
    "zhuTiLeiXing": "主体类型",
    "hangYe": "行业",
    "guiShuDi": "归属地",
    "lianXiRen": "联系人",
    "lianXiDianHua": "联系电话",
    "youXiang": "邮箱",
    "danWeiJieShao": "单位简介",
}


def diff_and_log(dengji_id: int, old: dict, new: dict,
                 ren: str, shiJian: str) -> List[dict]:
    """对比新旧值，把变动字段逐条落库，返回记录列表。"""
    changed = []
    for key, label in ZI_DUAN_NAME.items():
        jiu = str(old.get(key) or "")
        xin = str(new.get(key) or "")
        if jiu != xin:
            add(dengji_id, label, jiu, xin, ren, shiJian)
            changed.append({"ziDuan": label, "jiuZhi": jiu, "xinZhi": xin})
    return changed
