# 活动状态机：流转规则集中放这一处，页面按钮和接口校验都读它
# 每个状态列出可流转到的目标状态

FLOW = {
    "草稿": ["已发布", "已取消"],
    "已发布": ["进行中", "已取消", "已结束"],
    "进行中": ["已结束", "已取消"],
    "已结束": [],
    "已取消": [],
}

# 状态对应的操作建议，页面按钮文案用
ACTION = {
    "草稿": "发布",
    "已发布": "开始活动",
    "进行中": "结束活动",
    "已结束": "已归档",
    "已取消": "已取消",
}

# 活动大厅可见的状态
VISIBLE = ("已发布", "进行中")

# 可删除的状态：没对会员开放过的才能删
DELETABLE = ("草稿", "已取消", "已结束")

# 允许编辑基本信息的状态
EDITABLE = ("草稿",)


def can_flow(cur, target):
    return target in FLOW.get(cur, [])


def hint(cur):
    return ACTION.get(cur, "")


def deletable(cur):
    return cur in DELETABLE


def editable(cur):
    return cur in EDITABLE


def visible(cur):
    return cur in VISIBLE


def label(cur):
    # 状态徽章配色档位，页面按这个上色
    if cur == "草稿":
        return "gray"
    if cur == "已发布":
        return "blue"
    if cur == "进行中":
        return "green"
    if cur == "已结束":
        return "dark"
    return "red"
