"""申请状态与流转环节名，前后端共用一份，避免两边写死不一致。"""

DENGJI_ZHUANGTAI = (
    "daiShenHe",      # 待审核
    "shenHeZhong",    # 审核中
    "yiTongGuo",      # 已通过
    "yiBoHui",        # 已驳回
    "yiCheHui",       # 已撤回
)

DANGAN_ZHUANGTAI = (
    "yiRuCun",        # 已入驻
    "yiTingYong",     # 已停用
)


def jiaoSeName(role: str) -> str:
    return {"admin": "管理员", "reviewer": "审核员", "applicant": "申请人"}.get(role, role)
