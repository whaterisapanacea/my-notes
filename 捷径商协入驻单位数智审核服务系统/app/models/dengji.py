"""入驻申请单模型。"""


DENGJI_FIELDS = (
    "danHao", "danWeiMingCheng", "tongYiSheHuiXinYongDaiMa", "zhuTiLeiXing",
    "hangYe", "guiShuDi", "lianXiRen", "lianXiDianHua", "youXiang",
    "danWeiJieShao", "zhuangTai", "tianBaoZhuangTai", "tiJiaoRen",
    "tiJiaoShiJian", "shenHeJieDuan", "guiDangShiJian",
)


class Dengji:
    def __init__(self, row):
        for f in DENGJI_FIELDS:
            setattr(self, f, row[f] if f in row.keys() else None)

    def to_dict(self):
        return {f: getattr(self, f) for f in DENGJI_FIELDS}
