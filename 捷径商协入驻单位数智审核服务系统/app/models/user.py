"""系统账号模型。"""


class User:
    def __init__(self, row):
        self.id = row["id"]
        self.account = row["account"]
        self.xingMing = row["xingMing"]
        self.jiaoSe = row["jiaoSe"]
        self.zhuangTai = row["zhuangTai"]
        self.chuangJianShiJian = row["chuangJianShiJian"]

    def to_dict(self):
        return {
            "id": self.id,
            "account": self.account,
            "xingMing": self.xingMing,
            "jiaoSe": self.jiaoSe,
            "zhuangTai": self.zhuangTai,
            "chuangJianShiJian": self.chuangJianShiJian,
        }

    @staticmethod
    def from_row(row):
        return User(row)
