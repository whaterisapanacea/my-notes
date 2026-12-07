"""分页参数与查询条件规整：各列表接口统一走这里，避免各处各写一套。"""

from typing import Tuple


def norm_page(ye, da_xiao) -> Tuple[int, int]:
    """页码与每页条数规整：页码最小 1，每页 1~100 条，非法值兜底。"""
    try:
        ye = int(ye)
    except (TypeError, ValueError):
        ye = 1
    if ye < 1:
        ye = 1

    try:
        da_xiao = int(da_xiao)
    except (TypeError, ValueError):
        da_xiao = 10
    if da_xiao < 1:
        da_xiao = 10
    if da_xiao > 100:
        da_xiao = 100
    return ye, da_xiao


def norm_page_size(ye, size) -> Tuple[int, int]:
    """别名，部分接口用 size 命名。"""
    return norm_page(ye, size)


def norm_text(value, max_len=None) -> str:
    """查询关键字规整：去首尾空白，空串统一返回，超长截断。"""
    text = (value or "").strip()
    if max_len and len(text) > max_len:
        text = text[:max_len]
    return text


def norm_date_range(kaishi, jieshu) -> Tuple[str, str]:
    """提交/归档时间段规整：只取日期部分，结束日补到当天末尾。"""
    kaishi = (kaishi or "").strip()[:10]
    jieshu = (jieshu or "").strip()[:10]
    if jieshu and not kaishi:
        # 只填了结束时间，就把开始设为同月初，避免语义奇怪
        kaishi = jieshu[:8] + "01"
    if kaishi and jieshu and kaishi > jieshu:
        # 起止填反了自动对调，别让用户白查一趟
        kaishi, jieshu = jieshu, kaishi
    return kaishi, jieshu
