from app.common.helpers import (bad_request, check_password,
                                 conflict, hash_password,
                                 need_fields, now_str)
from app.dao import user_dao, session_dao

VALID_ROLES = ("管理员", "审核员", "普通会员")


def login(username, password):
    user = user_dao.find_by_username(username.strip())
    if not user or not check_password(password, user["password_hash"]):
        return None
    if not user["zhuang_tai"]:
        bad_request("这个账号被停用了，找管理员开通")
    token = session_dao.create(user["id"], now_str())
    user_dao.touch_last_login(user["id"])
    return {
        "token": token,
        "id": user["id"],
        "username": user["username"],
        "ming_cheng": user["ming_cheng"],
        "role": user["role"],
    }


def list_page(ming_cheng="", ye=1, da_xiao=10):
    return user_dao.list_page(ming_cheng, ye, da_xiao)


def add(data):
    username = data.username.strip()
    ming_cheng = data.ming_cheng.strip()
    role = data.role
    password = data.password.strip()
    need_fields(data, "username", "ming_cheng", "password")
    _check_username(username)
    _check_password(password)
    if role not in VALID_ROLES:
        bad_request("角色只能是管理员、审核员、普通会员")
    if user_dao.find_by_username(username):
        from app.common.helpers import conflict
        conflict("用户名已经存在，换一个")
    return user_dao.add(username, hash_password(password),
                        ming_cheng, role)


def update(user_id, data, current_id):
    ming_cheng = data.ming_cheng.strip()
    role = data.role
    password = (data.password or "").strip()
    if role not in VALID_ROLES:
        bad_request("角色只能是管理员、审核员、普通会员")
    if password:
        _check_password(password)
    old = user_dao.find_by_id(user_id)
    if not old:
        from app.common.helpers import not_found
        not_found("账号不存在")
    user_dao.update(user_id, ming_cheng, role,
                    hash_password(password) if password
                    else old["password_hash"], data.zhuang_tai)
    # 改了密码就把旧会话清掉，强制重新登录
    if password:
        session_dao.delete_by_user(user_id)


def delete(user_id, current_id):
    if user_id == current_id:
        bad_request("不能删除当前登录的账号")
    old = user_dao.find_by_id(user_id)
    if not old:
        from app.common.helpers import not_found
        not_found("账号不存在")
    if user_dao.count_admins() <= 1 and old["role"] == "管理员":
        bad_request("至少保留一个管理员，不能删")
    user_dao.delete(user_id)


def profile(user_id):
    # 当前登录账号详情，账号管理页用
    row = user_dao.find_by_id(user_id)
    if not row:
        from app.common.helpers import not_found
        not_found("账号不存在")
    return dict(row)


def session_count(user_id):
    return session_dao.count_by_user(user_id)


def count_today_login():
    return user_dao.count_today_login()


def role_count():
    # 各角色账号数，看板账号卡片用
    return user_dao.count_by_role()


def change_own_password(user_id, old_password, new_password):
    # 登录页改密码：验旧密码再换新
    old = user_dao.find_by_id(user_id)
    if not old:
        from app.common.helpers import not_found
        not_found("账号不存在")
    if not check_password(old_password, old["password_hash"]):
        bad_request("旧密码不对")
    _check_password(new_password)
    if new_password == old_password:
        bad_request("新密码和旧密码一样")
    user_dao.update(user_id, old["ming_cheng"], old["role"],
                    hash_password(new_password), old["zhuang_tai"])
    session_dao.delete_by_user(user_id)
    return True


def reset_password(user_id, password):
    # 忘记密码时管理员重置，重置后旧会话失效
    _check_password(password)
    old = user_dao.find_by_id(user_id)
    if not old:
        from app.common.helpers import not_found
        not_found("账号不存在")
    user_dao.update(user_id, old["ming_cheng"], old["role"],
                    hash_password(password), old["zhuang_tai"])
    session_dao.delete_by_user(user_id)
    return True


def _check_username(username):
    import re
    if not re.match(r"^[\w\u4e00-\u9fa5]{3,20}$", username):
        bad_request("用户名3到20位，只能是字母、数字、下划线或中文")


def _check_password(password):
    if len(password) < 6:
        bad_request("密码至少6位")


def role_menu(role):
    # 各角色能进的菜单，页面渲染侧边栏用
    menus = [
        {"key": "tongji", "name": "数据统计看板"},
        {"key": "huodong", "name": "活动管理"},
        {"key": "baoming", "name": "报名审核"},
        {"key": "canhui", "name": "参会台账"},
        {"key": "search", "name": "报名明细检索"},
        {"key": "baobiao", "name": "台账报表"},
        {"key": "tongzhi", "name": "消息通知"},
        {"key": "fujian", "name": "活动附件"},
    ]
    if role == "管理员":
        menus += [
            {"key": "fenlei", "name": "活动分类"},
            {"key": "moban", "name": "报名表单配置"},
            {"key": "yonghu", "name": "账号管理"},
        ]
    return menus
