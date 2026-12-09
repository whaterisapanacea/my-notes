from pydantic import BaseModel


class DengLuIn(BaseModel):
    username: str
    password: str


class YongHuIn(BaseModel):
    username: str
    ming_cheng: str
    role: str
    password: str
    zhuang_tai: int = 1


class YongHuUpdateIn(BaseModel):
    ming_cheng: str
    role: str
    password: str = ""
    zhuang_tai: int = 1


class FenleiIn(BaseModel):
    ming_cheng: str
    pai_xu: int = 0
    qiyong: int = 1


class HuodongIn(BaseModel):
    ming_cheng: str
    fenlei_id: int = 0
    kaishi_shijian: str
    jieshu_shijian: str
    di_zhi: str
    jianjie: str = ""
    bao_ming_shang_xian: int = 100
    moban_id: int = 0


class HuodongStatusIn(BaseModel):
    zhuang_tai: str


class MobanIn(BaseModel):
    ming_cheng: str
    shi_yong_fan_wei: str = "全部活动"
    gai_lue: str = ""
    fields: list = []


class BaomingSubmitIn(BaseModel):
    huodong_id: int
    xing_ming: str
    dan_wei: str
    shou_ji_phone: str
    you_xiang: str = ""
    zi_ding_yi: str = "{}"


class ShenHeIn(BaseModel):
    shen_he_result: str
    shen_he_yi_jian: str = ""


class ReauditIn(BaseModel):
    shen_he_result: str = "驳回"
    shen_he_yi_jian: str = ""


class QiandaoIn(BaseModel):
    shou_ji_phone: str
    he_xiao_ren: str = ""


class BatchSignInIn(BaseModel):
    phones: list = []
    he_xiao_ren: str = ""


class AddManualIn(BaseModel):
    huodong_id: int
    xing_ming: str
    dan_wei: str
    shou_ji_phone: str


class TongzhiIn(BaseModel):
    biao_ti: str
    nei_rong: str
    tui_song_lei_xing: str
    tui_song_huo_dong_id: int = 0


class MobanCloneIn(BaseModel):
    ming_cheng: str
