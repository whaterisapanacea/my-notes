"""操作历史查询，只读。"""

from app.common.pagination import norm_date_range, norm_page, norm_text
from app.dao import riZhi_dao

CAOZUO_LEIXING_NAME = {
    "denglu": "登录",
    "dengchu": "登出",
    "tianjia": "提交申请",
    "xiugai": "修改申请",
    "shanchu": "删除申请",
    "chehui": "撤回申请",
    "tianbao": "填报资料",
    "shangchuan": "上传材料",
    "shanchuwenjian": "删除材料",
    "tongguo": "审核通过",
    "bohui": "审核驳回",
    "tongguohuan": "环节流转",
    "guidang": "自动归档",
    "biangengshenhe": "变更审批",
    "chuangjianbiangeng": "发起变更",
    "dangjian": "代录建档",
    "xiugaidangan": "编辑档案",
    "tingyong": "停用档案",
    "huifu": "启用档案",
    "shanchudangan": "删除档案",
    "peizhipeiliu": "配置流程",
    "shanuchuliu": "删除流程",
    "gaimima": "修改密码",
    "jiaoseguanli": "角色管理",
    "yonghuguanli": "账号管理",
}


def query_list(params: dict) -> dict:
    ye, da_xiao = norm_page(params.get("ye", 1), params.get("daXiao", 10))
    kaishi, jieshu = norm_date_range(params.get("kaishi", ""),
                                     params.get("jieshu", ""))
    result = riZhi_dao.list_riZhi(
        guanLianBianHao=norm_text(params.get("guanLianBianHao", ""), 30),
        caoZuoLeiXing=params.get("caoZuoLeiXing", ""),
        caoZuoRen=norm_text(params.get("caoZuoRen", ""), 30),
        kaishi=kaishi,
        jieshu=jieshu,
        ye=ye,
        da_xiao=da_xiao,
    )
    for item in result["list"]:
        item["caoZuoLeiXingName"] = CAOZUO_LEIXING_NAME.get(
            item["caoZuoLeiXing"], item["caoZuoLeiXing"])
    return result


def lie_leiXing() -> dict:
    """给前端筛选下拉用。"""
    items = []
    for key, name in CAOZUO_LEIXING_NAME.items():
        items.append({"value": key, "label": name})
    return {"list": items}


def lie_denglu_history(user: dict, params: dict) -> dict:
    """登录历史：只查登录/登出记录，账号维度追溯用。"""
    ye, da_xiao = norm_page(params.get("ye", 1), params.get("daXiao", 10))
    result = riZhi_dao.list_riZhi(
        caoZuoLeiXing="denglu", ye=ye, da_xiao=da_xiao,
    )
    result["list"] = [r for r in result["list"]
                     if r["caoZuoLeiXing"] in ("denglu", "dengchu")]
    for item in result["list"]:
        item["caoZuoLeiXingName"] = CAOZUO_LEIXING_NAME.get(
            item["caoZuoLeiXing"], item["caoZuoLeiXing"])
    result["total"] = len(result["list"])
    return result
