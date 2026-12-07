"""入驻申请、填报资料、资质材料相关业务。"""

import json
import os
import sqlite3
from typing import Optional

from fastapi import UploadFile

from app.common.bianHao import gen_danHao, now_str
from app.common.format_util import check_date, check_money
from app.common.pagination import (norm_date_range, norm_page, norm_text)
from app.common.validate import (check_email, check_name, check_phone,
                                 check_uscc, check_wenJianXing)
from app.dao import (caiLiao_qingDan_dao, dengji_dao, riZhi_dao,
                     shenHe_dao, ziDian_dao)
from app.dao.dengji_bianGeng_dao import diff_and_log
from app.dao.dengji_dao import save_upload_file
from app.services.liShi_service import CAOZUO_LEIXING_NAME as LIUSHI_NAME

WENJIAN_LEIXING = ("yyzzzz", "zzzs", "qt")


class BizError(Exception):
    def __init__(self, msg: str):
        self.msg = msg


def _log(user: dict, leixing: str, bianHao: str, neiRong: str):
    riZhi_dao.add(leixing, user["xingMing"], user["id"], bianHao,
                  neiRong, now_str())


def _check_in_dictionaries(hangYe: str, diFang: str) -> None:
    """行业、归属地必须已在字典中，避免自由填写破坏统计口径。"""
    hangYeList = ziDian_dao.list_hangYe()
    diFangList = ziDian_dao.list_diFang()
    if hangYe not in [h["hangYeMingCheng"] for h in hangYeList]:
        raise BizError("行业不在字典里，请联系管理员先在字典中维护")
    if diFang not in [d["diFangMingCheng"] for d in diFangList]:
        raise BizError("归属地不在字典里，请联系管理员先在字典中维护")


def tian_jia(user: dict, data: dict) -> dict:
    mingCheng = check_name(data.get("danWeiMingCheng", ""))
    daima = check_uscc(data.get("tongYiSheHuiXinYongDaiMa", ""))
    leixing = data.get("zhuTiLeiXing", "")
    if leixing not in ("qiYe", "jiGou"):
        raise BizError("主体类型只能是企业或机构")
    hangYe = check_name(data.get("hangYe", ""))
    diFang = check_name(data.get("guiShuDi", ""))
    lianXiRen = check_name(data.get("lianXiRen", ""))
    dianHua = check_phone(data.get("lianXiDianHua", ""))
    youXiang = check_email(data.get("youXiang", ""))
    jieShao = (data.get("danWeiJieShao", "") or "").strip()
    if len(jieShao) > 500:
        raise BizError("单位简介最多 500 字")

    # 同一信用代码在有效状态下不允许重复提交
    if dengji_dao.count_active_by_daima(daima) > 0:
        raise BizError("这个统一社会信用代码已有在办或已通过的申请")

    # 单号撞了极少见，撞上就换个号再来
    dengji_id = 0
    for _ in range(5):
        try:
            dengji_id = dengji_dao.add_dengji({
                "danHao": gen_danHao(), "danWeiMingCheng": mingCheng, "daima": daima,
                "zhuTiLeiXing": leixing, "hangYe": hangYe, "guiShuDi": diFang,
                "lianXiRen": lianXiRen, "lianXiDianHua": dianHua,
                "youXiang": youXiang, "danWeiJieShao": jieShao,
                "zhuangTai": "daiShenHe", "tianBaoZhuangTai": "weiTianBao",
                "tiJiaoRen": user["xingMing"], "tiJiaoShiJian": now_str(),
                "shenHeJieDuan": 1,
            })
            break
        except sqlite3.IntegrityError:
            continue
    if not dengji_id:
        raise BizError("申请单号生成失败，请重试")
    row = dengji_dao.get_dengji(dengji_id)
    _log(user, "tianjia", row["danHao"],
         f"提交入驻申请：{mingCheng}（{leixing == 'qiYe' and '企业' or '机构'}）")
    return {"id": dengji_id, "danHao": row["danHao"]}


def gai_ji(user: dict, dengji_id: int, data: dict) -> dict:
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if dan["zhuangTai"] != "daiShenHe":
        raise BizError("只有待审核的申请能改，已流转的改不了")
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能改自己提交的申请")

    mingCheng = check_name(data.get("danWeiMingCheng", ""))
    daima = check_uscc(data.get("tongYiSheHuiXinYongDaiMa", ""))
    leixing = data.get("zhuTiLeiXing", "")
    if leixing not in ("qiYe", "jiGou"):
        raise BizError("主体类型只能是企业或机构")
    hangYe = check_name(data.get("hangYe", ""))
    diFang = check_name(data.get("guiShuDi", ""))
    lianXiRen = check_name(data.get("lianXiRen", ""))
    dianHua = check_phone(data.get("lianXiDianHua", ""))
    youXiang = check_email(data.get("youXiang", ""))
    jieShao = (data.get("danWeiJieShao", "") or "").strip()
    if len(jieShao) > 500:
        raise BizError("单位简介最多 500 字")
    # 换成别的行业/归属地时同样校验字典
    _check_in_dictionaries(hangYe, diFang)

    # 换成别的信用代码时同样查重
    if daima != dan["tongYiSheHuiXinYongDaiMa"] \
            and dengji_dao.count_active_by_daima(daima) > 0:
        raise BizError("这个统一社会信用代码已有在办或已通过的申请")

    new_values = {
        "danWeiMingCheng": mingCheng,
        "tongYiSheHuiXinYongDaiMa": daima,
        "zhuTiLeiXing": leixing,
        "hangYe": hangYe, "guiShuDi": diFang,
        "lianXiRen": lianXiRen, "lianXiDianHua": dianHua,
        "youXiang": youXiang,
        "danWeiJieShao": jieShao,
    }
    dengji_dao.update_dengji(dengji_id, new_values)
    # 字段级留痕：改了什么、旧值新值都记下来
    diff_and_log(dengji_id, dan, new_values,
                 user["xingMing"], now_str())
    _log(user, "xiugai", dan["danHao"],
         f"修改申请资料：{mingCheng}（字段级留痕已记录）")
    return {"ok": True}


def xinXi(user: dict, dengji_id: int) -> dict:
    """申请详情聚合：主表 + 填报 + 材料 + 审核记录 + 关联操作日志。"""
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能看自己的申请")
    ziLiao = hui_ziLiao(user, dengji_id)
    wenJian = lie_wenJian(user, dengji_id)
    jieDuan = shenHe_dao.list_jieDuan(dengji_id)
    riZhi = riZhi_dao.list_riZhi(guanLianBianHao=dan["danHao"],
                                ye=1, da_xiao=50)
    for item in riZhi["list"]:
        item["caoZuoLeiXingName"] = LIUSHI_NAME.get(
            item["caoZuoLeiXing"], item["caoZuoLeiXing"])
    return {"dan": dan, "ziLiao": ziLiao, "wenJian": wenJian,
            "jieDuan": jieDuan, "riZhi": riZhi,
            "bianGengRiZhi": dengji_dao.list_bianGeng_riZhi(dengji_id),
            "queShaoCaiLiao": caiLiao_qingDan_dao.missing_required(
                dengji_id, dan["zhuTiLeiXing"])}


def chong_tiJiao(user: dict, dengji_id: int) -> dict:
    """撤回后的申请可修改后重新提交，回到待审核。"""
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能重新提交自己提交的申请")
    if dan["zhuangTai"] != "yiCheHui":
        raise BizError("只有已撤回的申请能重新提交")
    dengji_dao.update_dengji_status(dengji_id, "daiShenHe")
    dengji_dao.update_dengji_jieduan(dengji_id, 1)
    _log(user, "chongtijiao", dan["danHao"],
         f"撤回后重新提交申请：{dan['danWeiMingCheng']}")
    return {"ok": True}


def shan_chu(user: dict, dengji_id: int) -> dict:
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能删自己提交的申请")
    if dan["zhuangTai"] not in ("daiShenHe", "yiCheHui") \
            and user["jiaoSe"] != "admin":
        raise BizError("已进入审核的申请不能删")
    dengji_dao.delete_dengji(dengji_id)
    _log(user, "shanchu", dan["danHao"], f"删除申请单：{dan['danWeiMingCheng']}")
    return {"ok": True}


def che_hui(user: dict, dengji_id: int, yuanYin: str = "") -> dict:
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能撤回自己提交的申请")
    if dan["zhuangTai"] != "daiShenHe":
        raise BizError("只有刚提交还没被审核的申请能撤回")
    if not dengji_dao.chehui_dengji(dengji_id):
        raise BizError("撤回失败，可能已被审核员取走")
    yuanYin = (yuanYin or "").strip()
    detail = f"撤回申请：{dan['danWeiMingCheng']}"
    if yuanYin:
        detail += f"（原因：{yuanYin}）"
    _log(user, "chehui", dan["danHao"], detail)
    return {"ok": True}


def tian_qingDan(user: dict, data: dict) -> dict:
    """管理员维护材料清单：必传/选传按主体类型配置。"""
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护材料清单")
    zhuTi = data.get("zhuTiLeiXing", "")
    if zhuTi not in ("qiYe", "jiGou"):
        raise BizError("主体类型只能是企业或机构")
    leiXing = check_name(data.get("leiXing", ""))
    mingCheng = check_name(data.get("leiXingMingCheng", ""))
    biXiao = 1 if data.get("biXiao") in (1, "1", "必传", "true") else 0
    caiLiao_qingDan_dao.add_qingDan(zhuTi, leiXing, mingCheng,
                                    biXiao, (data.get("beiZhu") or "").strip())
    _log(user, "cailiaomanage", "",
         f"新增材料清单：{zhuTi} {mingCheng}（{'必传' if biXiao else '选传'}）")
    return {"ok": True}


def gai_qingDan(user: dict, id: int, data: dict) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护材料清单")
    leiXing = check_name(data.get("leiXing", ""))
    mingCheng = check_name(data.get("leiXingMingCheng", ""))
    biXiao = 1 if data.get("biXiao") in (1, "1", "必传", "true") else 0
    if not caiLiao_qingDan_dao.update_qingDan(id, leiXing, mingCheng,
                                              biXiao,
                                              (data.get("beiZhu") or "").strip()):
        raise BizError("清单项不存在")
    _log(user, "cailiaomanage", "", f"修改材料清单第 {id} 项")
    return {"ok": True}


def shan_qingDan(user: dict, id: int) -> dict:
    if user["jiaoSe"] != "admin":
        raise BizError("只有管理员能维护材料清单")
    if not caiLiao_qingDan_dao.delete_qingDan(id):
        raise BizError("清单项不存在")
    _log(user, "cailiaomanage", "", f"删除材料清单第 {id} 项")
    return {"ok": True}


def query_list(user: dict, params: dict) -> dict:
    """申请人只看自己的单，其余角色全量；查询参数统一规整。"""
    ye, da_xiao = norm_page(params.get("ye", 1), params.get("daXiao", 10))
    kaishi, jieshu = norm_date_range(params.get("kaishi", ""),
                                     params.get("jieshu", ""))
    data = {
        "mingCheng": norm_text(params.get("mingCheng", ""), 60),
        "daima": norm_text(params.get("daima", ""), 18),
        "leixing": params.get("leixing", ""),
        "hangYe": params.get("hangYe", ""),
        "diFang": params.get("diFang", ""),
        "zhuangTai": params.get("zhuangTai", ""),
        "kaishi": kaishi,
        "jieshu": jieshu,
        "ye": ye,
        "daXiao": da_xiao,
    }
    if user["jiaoSe"] == "applicant":
        data["suoshuYongHu"] = user["xingMing"]
    data["da_xiao"] = data.pop("daXiao")
    rows = dengji_dao.list_dengji(**data)
    # 每行补上缺的必传材料名，前端列表直接提示
    for r in rows["list"]:
        missing = caiLiao_qingDan_dao.missing_required(
            r["id"], r["zhuTiLeiXing"])
        r["queShaoCaiLiao"] = "、".join(
            m["leiXingMingCheng"] for m in missing) or ""
    return rows


def _ziLiao_dict(ziLiao: Optional[dict], leixing: str) -> dict:
    """把填报资料按主体类型拆成两组字段，前端按类型取用。"""
    result = {"qiYe": {}, "jiGou": {}, "tianBaoShiJian": ""}
    if not ziLiao:
        return result
    result["tianBaoShiJian"] = ziLiao["tianBaoShiJian"]
    try:
        result["qiYe"] = json.loads(ziLiao["qiYeZiLiao"] or "{}")
        result["jiGou"] = json.loads(ziLiao["jiGouZiLiao"] or "{}")
    except json.JSONDecodeError:
        # 老数据坏了别让整页崩掉，给空对象兜底
        result["qiYe"] = {}
        result["jiGou"] = {}
    return result


def hui_ziLiao(user: dict, dengji_id: int) -> dict:
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能看自己的申请")
    ziLiao = dengji_dao.get_ziLiao(dengji_id)
    return _ziLiao_dict(ziLiao, dan["zhuTiLeiXing"])


def bao_ziLiao(user: dict, dengji_id: int, data: dict) -> dict:
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if dan["zhuangTai"] != "daiShenHe":
        raise BizError("申请进入审核后不能再填报")
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能填报自己的申请")

    leixing = dan["zhuTiLeiXing"]
    zi = dengji_dao.get_ziLiao(dengji_id)
    old_qiye = json.loads((zi or {}).get("qiYeZiLiao") or "{}")
    old_jigou = json.loads((zi or {}).get("jiGouZiLiao") or "{}")

    if leixing == "qiYe":
        block = data.get("qiYe", {})
        zhuCai = (block.get("zhuCaiZiBen", "") or "").strip()
        if not zhuCai:
            raise BizError("注册资本必填")
        try:
            zhuCai = check_money(zhuCai)
        except ValueError as e:
            raise BizError(str(e))
        faRen = (block.get("faRen", "") or "").strip()
        if not faRen:
            raise BizError("法人代表必填")
        if len(faRen) > 30:
            raise BizError("法人代表最多 30 字")
        if len(block.get("jingYingFanWei", "")) > 300:
            raise BizError("经营范围最多 300 字")
        chengLi = (block.get("chengLiRiQi", "") or "").strip()
        if chengLi:
            try:
                chengLi = check_date(chengLi, "成立日期")
            except ValueError as e:
                raise BizError(str(e))
        old_qiye = {
            "zhuCaiZiBen": zhuCai,
            "jingYingFanWei": (block.get("jingYingFanWei", "") or "").strip(),
            "faRen": faRen,
            "chengLiRiQi": chengLi,
        }
    else:
        block = data.get("jiGou", {})
        xingZhi = (block.get("jiGouXingZhi", "") or "").strip()
        if not xingZhi:
            raise BizError("机构性质必填")
        if len(xingZhi) > 50:
            raise BizError("机构性质最多 50 字")
        if len(block.get("yewuFanWei", "")) > 300:
            raise BizError("业务范围最多 300 字")
        chengLi = (block.get("chengLiRiQi", "") or "").strip()
        if chengLi:
            try:
                chengLi = check_date(chengLi, "成立日期")
            except ValueError as e:
                raise BizError(str(e))
        old_jigou = {
            "jiGouXingZhi": xingZhi,
            "yewuFanWei": (block.get("yewuFanWei", "") or "").strip(),
            "zhuGuanDanWei": (block.get("zhuGuanDanWei", "") or "").strip(),
            "chengLiRiQi": chengLi,
        }

    qiYe_json = json.dumps(old_qiye, ensure_ascii=False)
    jiGou_json = json.dumps(old_jigou, ensure_ascii=False)
    dengji_dao.save_ziLiao(dengji_id, qiYe_json, jiGou_json, now_str())
    _log(user, "tianbao", dan["danHao"],
         f"填报{'企业' if leixing == 'qiYe' else '机构'}资料")
    return {"ok": True}


async def shang_wenJian(user: dict, dengji_id: int,
                        file: UploadFile, leiXing: str,
                        mingCheng: str) -> dict:
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if dan["zhuangTai"] != "daiShenHe":
        raise BizError("申请进入审核后不能再传材料")
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能给自己的申请传材料")
    if leiXing not in WENJIAN_LEIXING:
        raise BizError("材料类型不对")
    mingCheng = (mingCheng or file.filename or "未命名材料").strip()
    # 同一申请单下材料名不重复
    if dengji_dao.wenJian_name_exists(dengji_id, mingCheng):
        raise BizError("这份材料已经传过了")
    if len(mingCheng) > 60:
        raise BizError("材料名称最多 60 字")

    # 从文件名里取扩展名再校验，只放行白名单格式
    file_name = file.filename or ""
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    xing = check_wenJianXing(ext)
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise BizError("单个材料不能超过 10MB")
    if not content:
        raise BizError("文件是空的")

    dao = save_upload_file(content, file.filename or "材料")
    dengji_dao.add_wenJian(dengji_id, mingCheng, leiXing, xing, dao,
                          user["xingMing"], now_str())
    _log(user, "shangchuan", dan["danHao"],
         f"上传材料：{mingCheng}（{len(content) // 1024}KB）")
    return {"ok": True, "mingCheng": mingCheng}


def lie_wenJian(user: dict, dengji_id: int) -> dict:
    dan = dengji_dao.get_dengji(dengji_id)
    if not dan:
        raise BizError("申请单不存在")
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能看自己的材料")
    files = dengji_dao.list_wenJian(dengji_id)
    # 前端只需要展示信息，文件路径不外泄
    for f in files:
        try:
            f["daXiaoKB"] = round(os.path.getsize(f["wenJianDao"]) / 1024)
        except OSError:
            f["daXiaoKB"] = 0
        f.pop("wenJianDao", None)
    return {"list": files, "leiXing": WENJIAN_LEIXING,
            "zhuTiLeiXing": dan["zhuTiLeiXing"]}


def shan_wenJian(user: dict, wenJian_id: int) -> dict:
    wen = dengji_dao.get_wenJian(wenJian_id)
    if not wen:
        raise BizError("材料不存在")
    dan = dengji_dao.get_dengji(wen["dengjiId"])
    if user["jiaoSe"] == "applicant" \
            and (wen["shangChuanRen"] != user["xingMing"]
                 or dan["tiJiaoRen"] != user["xingMing"]):
        raise BizError("只能删自己上传的材料")
    dengji_dao.delete_wenJian(wenJian_id)
    # 磁盘上的文件顺手清掉，不留垃圾
    try:
        if os.path.exists(wen["wenJianDao"]):
            os.remove(wen["wenJianDao"])
    except OSError:
        pass
    _log(user, "shanchuwenjian", dan["danHao"],
         f"删除材料：{wen['wenJianMingCheng']}")
    return {"ok": True}


def xiazai_wenJian(user: dict, wenJian_id: int) -> dict:
    wen = dengji_dao.get_wenJian(wenJian_id)
    if not wen:
        raise BizError("材料不存在")
    dan = dengji_dao.get_dengji(wen["dengjiId"])
    if user["jiaoSe"] == "applicant" and dan["tiJiaoRen"] != user["xingMing"]:
        raise BizError("只能下载自己申请的材料")
    if not os.path.exists(wen["wenJianDao"]):
        raise BizError("文件已经不在了，请联系管理员")
    _log(user, "xiazai", dengji_dao.get_dengji(wen["dengjiId"])["danHao"],
         f"下载材料：{wen['wenJianMingCheng']}")
    return wen
