"""行业与地区字典模型。"""


class ZiDianRow:
    def __init__(self, row):
        self.id = row["id"]
        self.mingCheng = row["hangYeMingCheng"] if "hangYeMingCheng" in row.keys() \
            else row["diFangMingCheng"]
        self.xuHao = row["xuHao"]
        self.beiZhu = row["beiZhu"] if "beiZhu" in row.keys() else None
        self.shengFen = row["shengFen"] if "shengFen" in row.keys() else None
        self.shiXian = row["shiXian"] if "shiXian" in row.keys() else None

    def to_dict(self):
        d = {"id": self.id, "mingCheng": self.mingCheng, "xuHao": self.xuHao}
        if self.beiZhu is not None:
            d["beiZhu"] = self.beiZhu
        if self.shengFen is not None:
            d["shengFen"] = self.shengFen
            d["shiXian"] = self.shiXian
        return d
