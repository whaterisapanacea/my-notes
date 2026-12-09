import time

# 登录失败限制：同一账号连续错 5 次锁 15 分钟，内存记录重启即清
MAX_FAIL = 5
LOCK_SECONDS = 15 * 60

_fail = {}
_lock = {}


def check(username):
    # 返回 (允许, 剩余秒数)
    now = time.time()
    locked_until = _lock.get(username)
    if locked_until and locked_until > now:
        return False, int(locked_until - now)
    if locked_until and locked_until <= now:
        _lock.pop(username, None)
        _fail.pop(username, None)
    return True, 0


def record_fail(username):
    count = _fail.get(username, 0) + 1
    _fail[username] = count
    if count >= MAX_FAIL:
        _lock[username] = time.time() + LOCK_SECONDS
        _fail.pop(username, None)
        return True
    return False


def clear(username):
    _fail.pop(username, None)
    _lock.pop(username, None)


def fail_count(username):
    return _fail.get(username, 0)
