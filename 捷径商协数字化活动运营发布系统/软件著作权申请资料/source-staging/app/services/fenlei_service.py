from app.common.helpers import bad_request, not_found
from app.dao import fenlei_dao, huodong_dao


def list_page(ming_cheng="", ye=1, da_xiao=10):
    return fenlei_dao.list_page(ming_cheng, ye, da_xiao)


def public_names():
    return fenlei_dao.public_names()


def add(data):
    name = data.ming_cheng.strip()
    need_name(name)
    if len(name) > 20:
        bad_request("分类名称别超过20个字")
    if fenlei_dao.find_by_name(name):
        bad_request("分类名称已经有了")
    if data.pai_xu < 0:
        bad_request("排序不能是负数")
    if data.qiyong not in (0, 1):
        bad_request("启用状态只能是启用或停用")
    return fenlei_dao.add(name, data.pai_xu, data.qiyong)


def update(fenlei_id, data):
    name = data.ming_cheng.strip()
    need_name(name)
    old = fenlei_dao.find_by_id(fenlei_id)
    if not old:
        not_found("分类不存在")
    if len(name) > 20:
        bad_request("分类名称别超过20个字")
    if old["ming_cheng"] != name and fenlei_dao.find_by_name(name):
        bad_request("分类名称已经有了")
    if data.pai_xu < 0:
        bad_request("排序不能是负数")
    fenlei_dao.update(fenlei_id, name, data.pai_xu, data.qiyong)


def delete(fenlei_id):
    old = fenlei_dao.find_by_id(fenlei_id)
    if not old:
        not_found("分类不存在")
    if fenlei_dao.count_huodong_by_fenlei(fenlei_id) > 0:
        bad_request("这个分类下还有活动，先把活动挪走或删掉")
    fenlei_dao.delete(fenlei_id)


def reorder(items):
    # 拖完排序一次提交：[{id, pai_xu}]
    for it in items:
        fenlei_dao.update(it["id"], _find_name(it["id"]), it["pai_xu"],
                          _find_qiyong(it["id"]))


def _find_name(fenlei_id):
    row = fenlei_dao.find_by_id(fenlei_id)
    return row["ming_cheng"] if row else ""


def _find_qiyong(fenlei_id):
    row = fenlei_dao.find_by_id(fenlei_id)
    return row["qiyong"] if row else 1


def count_all():
    return fenlei_dao.count_all()


def disabled_names():
    # 停用的分类名，活动编辑页下拉里剔除并提示
    rows = fenlei_dao.list_page("", ye=1, da_xiao=100)["rows"]
    return [r["ming_cheng"] for r in rows if not r["qiyong"]]


def check_move(fenlei_id, direction):
    # 挪之前先看有没有邻居可换
    row = fenlei_dao.find_by_id(fenlei_id)
    if not row:
        from app.common.helpers import not_found
        not_found("分类不存在")
    target = fenlei_dao.find_by_id(fenlei_id + direction)
    if not target:
        from app.common.helpers import bad_request
        bad_request("旁边没有分类了")
    return True


def move_order(fenlei_id, direction):
    # 上下移调整分类排序
    return fenlei_dao.move_order(fenlei_id, direction)


def need_name(name):
    if not name:
        bad_request("分类名称不能为空")


def usable_ids():
    # 活动编辑页下拉用：停用的分类不让再选
    rows = fenlei_dao.public_names()
    return [r["id"] for r in rows]


def with_counts():
    # 分类列表带活动数和报名数，页面直接展示
    result = []
    for f in fenlei_dao.list_page("", ye=1, da_xiao=100)["rows"]:
        bao = {}
        huodong_ids = []
        page = huodong_dao.list_page("", f["id"], "", "", "", ye=1, da_xiao=500)
        for a in page["rows"]:
            huodong_ids.append(a["id"])
        from app.dao import baoming_dao
        for i in huodong_ids:
            for k, v in baoming_dao.count_by_huodong(i).items():
                bao[k] = bao.get(k, 0) + v
        result.append({
            "id": f["id"], "ming_cheng": f["ming_cheng"],
            "pai_xu": f["pai_xu"], "qiyong": f["qiyong"],
            "huodong_count": f["huodong_count"],
            "baoming_count": sum(bao.values()),
        })
    return result
