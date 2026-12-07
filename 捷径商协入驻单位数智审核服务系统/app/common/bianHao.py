"""申请单号、档案编号、变更单号生成。"""

import random
from datetime import datetime


def _base(prefix: str) -> str:
    now = datetime.now()
    # 尾缀随机三位，同一秒内提交多单也不会撞号
    return prefix + now.strftime("%Y%m%d%H%M%S") + str(random.randint(100, 999))


def gen_danHao() -> str:
    return _base("SJ")


def gen_dangAnBianHao() -> str:
    return _base("DA")


def gen_bianGengBianHao() -> str:
    return _base("BG")


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
