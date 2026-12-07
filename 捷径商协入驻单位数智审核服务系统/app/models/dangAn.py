"""单位档案模型。"""


DANGAN_FIELDS = (
    "dangAnBianHao", "danWeiMingCheng", "tongYiSheHuiXinYongDaiMa",
    "zhuTiLeiXing", "hangYe", "guiShuDi", "lianXiRen", "lianXiDianHua",
    "youXiang", "danWeiJieShao", "zhuangTai", "guiDangShiJian",
    "guanLianDengJiId",
)


class DangAn:
    def __init__(self, row):
        for f in DANGAN_FIELDS:
            setattr(self, f, row[f] if f in row.keys() else None)

    def to_dict(self):
        return {f: getattr(self, f) for f in DANGAN_FIELDS}
