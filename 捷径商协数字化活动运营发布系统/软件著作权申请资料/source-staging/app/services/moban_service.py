import json

from app.common.helpers import bad_request, not_found
from app.dao import huodong_dao, moban_dao

VALID_TYPES = ("单行文本", "多行文本", "手机号", "邮箱", "数字", "单选")

# 内置字段，报名时强制收集，不允许模板里重复配置
BUILTIN_NAMES = ("姓名", "单位名称", "手机号码", "联系电话")

MAX_FIELDS = 20


def list_page(ming_cheng="", ye=1, da_xiao=10):
    return moban_dao.list_page(ming_cheng, ye, da_xiao)


def get(moban_id):
    row = moban_dao.find_by_id(moban_id)
    if not row:
        not_found("表单模板不存在")
    return row


def add(data):
    name = data.ming_cheng.strip()
    if not name:
        bad_request("模板名称不能为空")
    if len(name) > 30:
        bad_request("模板名称别超过30个字")
    if moban_dao.find_by_name(name):
        bad_request("模板名称已经有了")
    fields = check_fields(data.fields)
    return moban_dao.add(name, data.shi_yong_fan_wei.strip(),
                         data.gai_lue.strip(), fields)


def update(moban_id, data):
    get(moban_id)
    name = data.ming_cheng.strip()
    if not name:
        bad_request("模板名称不能为空")
    if len(name) > 30:
        bad_request("模板名称别超过30个字")
    if moban_dao.find_by_name(name) and not _same_name(moban_id, name):
        bad_request("模板名称已经有了")
    fields = check_fields(data.fields)
    moban_dao.update(moban_id, name, data.shi_yong_fan_wei.strip(),
                     data.gai_lue.strip(), fields)


def delete(moban_id):
    get(moban_id)
    if moban_dao.count_usage(moban_id) > 0:
        bad_request("模板已被活动使用，不能删除")
    moban_dao.delete(moban_id)


def count_all():
    return moban_dao.count_all()


def clone(moban_id, new_name):
    # 照着现有模板复制一份，改改就能用
    src = get(moban_id)
    if not new_name.strip():
        bad_request("新模板名称不能为空")
    if moban_dao.find_by_name(new_name.strip()):
        bad_request("模板名称已经有了")
    fields = []
    for f in src["fields"]:
        fields.append({
            "zi_ding_yi_ming_cheng": f["zi_ding_yi_ming_cheng"],
            "lei_xing": f["lei_xing"],
            "bi_xu": f["bi_xu"],
            "xu_hao": f["xu_hao"],
            "dan_xuan": f["dan_xuan"] or "",
            "xuan_xiang": f["xuan_xiang"] or "",
        })
    new_id = moban_dao.add(new_name.strip(),
                           src["shi_yong_fan_wei"], src["gai_lue"],
                           fields)
    return new_id


def check_fields(fields):
    if not fields:
        bad_request("模板至少要配一个字段")
    if len(fields) > MAX_FIELDS:
        bad_request("一个模板最多 %d 个字段" % MAX_FIELDS)
    names = []
    for f in fields:
        fname = (f.get("zi_ding_yi_ming_cheng") or "").strip()
        if not fname:
            bad_request("字段名称不能为空")
        if len(fname) > 20:
            bad_request("字段「%s」名称别超过20个字" % fname)
        if fname in BUILTIN_NAMES:
            bad_request("「%s」是系统自带字段，不用在模板里再配" % fname)
        if fname in names:
            bad_request("字段「%s」重复了" % fname)
        names.append(fname)
        if f.get("lei_xing") not in VALID_TYPES:
            bad_request("字段「%s」的类型不对" % fname)
        try:
            f["xu_hao"] = int(f.get("xu_hao") or 0)
            f["bi_xu"] = 1 if f.get("bi_xu") in (1, "1", "true", True) else 0
        except (TypeError, ValueError):
            bad_request("字段「%s」的序号或必填设置不对" % fname)
        if f["xu_hao"] < 0:
            bad_request("字段「%s」的序号不能是负数" % fname)
        if f["lei_xing"] == "单选":
            options = [o.strip() for o in
                       (f.get("xuan_xiang") or "").split(",") if o.strip()]
            if not options:
                bad_request("单选字段「%s」要填选项，用逗号隔开" % fname)
            f["xuan_xiang"] = ",".join(options)
    # 没填序号的按编辑顺序排，填了的保持原样
    auto = 0
    for f in fields:
        if not f["xu_hao"]:
            auto += 1
            f["xu_hao"] = auto
    return fields


def field_options(moban_id):
    # 单选字段的选项解析，报名页渲染 radio 用
    moban = get(moban_id)
    result = {}
    for f in moban["fields"]:
        if f["lei_xing"] == "单选":
            result[f["zi_ding_yi_ming_cheng"]] = [
                o.strip() for o in (f.get("xuan_xiang") or "").split(",")
                if o.strip()]
    return result


def _same_name(moban_id, name):
    row = moban_dao.find_by_name(name)
    return row and row["id"] == moban_id


def check_values(moban, values):
    # 按模板校验报名表的自定义字段，返回规整后的字典
    result = {}
    try:
        raw = json.loads(values) if values else {}
    except (ValueError, TypeError):
        raw = {}
    if not isinstance(raw, dict):
        raw = {}
    from app.common.field_types import validate_by_type
    for f in moban["fields"]:
        fname = f["zi_ding_yi_ming_cheng"]
        value = str(raw.get(fname, "") or "").strip()
        if f["bi_xu"] and not value:
            bad_request("「%s」是必填项，不能空着" % fname)
        if value:
            err = validate_by_type(f["lei_xing"], value)
            if err:
                bad_request("「%s」%s" % (fname, err))
            if f["lei_xing"] == "单选":
                options = [o.strip() for o in
                           (f.get("xuan_xiang") or "").split(",")
                           if o.strip()]
                if value not in options:
                    bad_request("「%s」的取值不在选项里" % fname)
        result[fname] = value
    return result


def usage_list(moban_id):
    # 模板被哪些活动引用，删除前页面提示用
    rows = huodong_dao.list_page("", 0, "", "", "", ye=1, da_xiao=100)
    return [dict(r) for r in rows["rows"]
            if r["moban_id"] == moban_id]


def field_labels(moban_id):
    # 模板字段标签，报名页与审核页展示用
    moban = moban_dao.find_by_id(moban_id)
    if not moban:
        return []
    return [{"name": f["zi_ding_yi_ming_cheng"],
             "lei_xing": f["lei_xing"],
             "bi_xu": f["bi_xu"]}
            for f in moban["fields"]]


def required_names(moban_id):
    # 必填字段名列表，报名校验提示用
    moban = moban_dao.find_by_id(moban_id)
    if not moban:
        return []
    return [f["zi_ding_yi_ming_cheng"]
            for f in moban["fields"] if f["bi_xu"]]


def empty_mobans():
    # 还没配字段的模板，列表页警示用
    rows = moban_dao.list_page("", ye=1, da_xiao=100)["rows"]
    return [dict(r) for r in rows if not r["field_count"]]
