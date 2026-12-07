"""变更申请模型。"""


BIANGENG_FIELDS = (
    "bianGengBianHao", "dangAnId", "danWeiMingCheng", "bianGengZiDuan",
    "jiuZhi", "xinZhi", "bianGengYuanYin", "zhuangTai", "tiJiaoRen",
    "tiJiaoShiJian", "shenHeRen", "shenHeShiJian",
)


class BianGeng:
    def __init__(self, row):
        for f in BIANGENG_FIELDS:
            setattr(self, f, row[f] if f in row.keys() else None)

    def to_dict(self):
        return {f: getattr(self, f) for f in BIANGENG_FIELDS}
