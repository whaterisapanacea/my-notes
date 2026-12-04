"""脱敏这一块说白了就一句话：别把用户的原文隐私直接丢给外面的模型。

我刚开始写的时候想得挺简单，后来发现字段名有中文有英文，乱七八糟的，
所以判断关键词那块中英文都写了一份，虽然看着有点啰嗦，但能用就行。
"""
from __future__ import annotations

import hashlib
import re
from typing import Any

# 下面几个正则都是凑合着用的，先把常见的手机号身份证邮箱挡住
# 要是以后有啥奇怪的格式再说，别一上来就想搞个万能的，容易翻车
PHONE = re.compile(r"^1[3-9]\d{9}$")
ID_CARD = re.compile(r"^\d{17}[\dXx]$")
EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
HTML = re.compile(r"<[^>]+>")


def _digest(value: str) -> str:
    # 把原文 hash 一下，变成一串看不懂的东西
    # 本来想用 md5，想想还是 sha256 吧，反正也不费事
    # 取前 16 位就够了，传太长也没啥意义
    hash_obj = hashlib.sha256(value.encode("utf-8"))
    hex_str = hash_obj.hexdigest()
    return hex_str[:16]


def mask_value(key: str, label: str, value: Any, sensitive: bool = False) -> Any:
    # 空值就直接扔回去，没啥好处理的
    if value is None:
        return None

    # value 传进来的不一定是字符串，先转成字符串再说
    wen_ben = str(value)

    # 字段名 + 标题拼一起，再转成小写
    # 这么干是因为有的表单用英文 key，有的用中文 label，得都照顾到
    ming_cheng = (key + label).lower()

    # 手机号：先看看像不像手机号，像就给个 hash，不像就标个 INVALID
    # sensitive 是表单那边显式标的敏感字段，这个优先级最高，得先看
    shi_shou_ji = False
    for guan_jian_ci in ("phone", "手机", "电话"):
        if guan_jian_ci in ming_cheng:
            shi_shou_ji = True
            break
    if sensitive or shi_shou_ji:
        if PHONE.match(wen_ben):
            return "PHONE:" + _digest(wen_ben)
        else:
            return "PHONE_INVALID"

    # 身份证：逻辑跟手机号差不多，格式对就 hash，不对就标 INVALID
    shi_shen_fen = False
    for guan_jian_ci in ("idcard", "身份证", "证件"):
        if guan_jian_ci in ming_cheng:
            shi_shen_fen = True
            break
    if shi_shen_fen:
        if ID_CARD.match(wen_ben):
            return "IDCARD:" + _digest(wen_ben)
        else:
            return "IDCARD_INVALID"

    # 银行卡号：这个简单粗暴，直接 hash 完事
    shi_yin_hang_ka = False
    for guan_jian_ci in ("bank", "银行卡", "卡号"):
        if guan_jian_ci in ming_cheng:
            shi_yin_hang_ka = True
            break
    if shi_yin_hang_ka:
        return "CARD:" + _digest(wen_ben)

    # 姓名：只留姓，后面的全用星号盖掉
    # 比如"张三丰"就变成"张**"
    shi_xing_ming = False
    for guan_jian_ci in ("name", "姓名"):
        if guan_jian_ci in ming_cheng:
            shi_xing_ming = True
            break
    if shi_xing_ming:
        xing = wen_ben[:1]
        # 星号数量算一下，len 小于 1 的时候用 max 挡一下，别弄出负数来
        xing_hao = "*" * max(0, len(wen_ben) - 1)
        return xing + xing_hao

    # 邮箱：把 @ 前面的部分遮掉，只留首字母和域名
    # split 用 maxsplit=1，防止有的奇怪邮箱里有多个 @
    if EMAIL.match(wen_ben):
        bu_fen = wen_ben.split("@", 1)
        yong_hu_ming = bu_fen[0]
        yu_ming = bu_fen[1]
        if len(yong_hu_ming) > 1:
            return yong_hu_ming[:1] + "***@" + yu_ming
        else:
            return "***@" + yu_ming

    # 地址：前 6 个字留着，后面加星号
    # 太短的话就全遮掉，别漏出去
    shi_di_zhi = False
    for guan_jian_ci in ("address", "地址"):
        if guan_jian_ci in ming_cheng:
            shi_di_zhi = True
            break
    if shi_di_zhi:
        if len(wen_ben) > 6:
            return wen_ben[:6] + "***"
        else:
            return "***"

    # 太长的内容：先把 html 标签去了，再截断到 500 字
    # 这一步放最后，因为前面的规则都得看完整内容才准
    if len(wen_ben) > 500:
        qing_diao_biao_qian = HTML.sub("", wen_ben)
        return qing_diao_biao_qian[:500]

    # 啥规则都没命中，就原样返回
    return wen_ben


def mask_fields(fields: list[dict[str, Any]], values: dict[str, Any]) -> dict[str, Any]:
    # 按字段一个一个过，只处理 values 里确实存在的 key
    jie_guo: dict[str, Any] = {}

    for field in fields:
        # fields 里可能是 dict，也可能是对象（pydantic 的那种），两种都得认
        if isinstance(field, dict):
            zi_duan_key = str(field.get("key", ""))
            zi_duan_label = str(field.get("label", ""))
            zi_duan_min_gan = bool(field.get("sensitive", False))
        else:
            zi_duan_key = str(getattr(field, "key", ""))
            zi_duan_label = str(getattr(field, "label", ""))
            zi_duan_min_gan = bool(getattr(field, "sensitive", False))

        # key 是空的，或者 values 里没这个值，就跳过
        if not zi_duan_key:
            continue
        if zi_duan_key not in values:
            continue

        # 真正脱敏就这一句，剩下的交给 mask_value 去折腾
        jie_guo[zi_duan_key] = mask_value(
            zi_duan_key, zi_duan_label, values[zi_duan_key], zi_duan_min_gan
        )

    return jie_guo
