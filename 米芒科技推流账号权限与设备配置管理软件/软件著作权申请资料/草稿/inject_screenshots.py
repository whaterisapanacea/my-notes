import re
from pathlib import Path

md_path = Path('操作手册.md')
text = md_path.read_text(encoding='utf-8')

# Module order in document = order of placeholders.
# Each module maps to screenshot file(s).
module_files = [
    ('00-login.jpeg',),                    # 1 登录
    ('01-yonghu.jpeg',),                   # 2 账号管理
    ('02-fenzu.jpeg',),                    # 3 分组管理
    ('03-juese.jpeg',),                    # 4 角色管理
    ('04-shebei.jpeg',),                   # 5 设备管理
    ('06-beifen.jpeg',),                   # 6 配置备份
    ('09-canshu.jpeg',),                   # 7 参数管理
    ('12-zhuangtai.jpeg', '13-shebei-zhuangtai.jpeg'),  # 8 状态记录（账号+设备）
    ('14-rizhi.jpeg',),                    # 9 操作日志
    ('19-quanxian.jpeg',),                 # 10 权限变更记录
    ('20-peizhi.jpeg',),                   # 11 配置变更记录
    ('21-yichang.jpeg',),                  # 12 异常登录提醒
    ('07-guilue.jpeg',),                   # 13 备份策略
    ('08-moban.jpeg',),                    # 14 参数模板
    ('10-jianhui.jpeg',),                  # 15 校验规则
    ('11-xunjian.jpeg',),                  # 16 设备巡检
    ('15-huihua.jpeg',),                   # 17 会话管理
    ('05-bindmap.jpeg',),                  # 18 绑定一览
    ('16-changyong-ip.jpeg',),            # 19 常用登录 IP
    ('17-jiaoge.jpeg',),                   # 20 账号移交
    ('18-weihu.jpeg',),                    # 21 维护
]

pattern = re.compile(r'【图 7-\d+ 截图预留：(.+?)】')

fig_counter = 0
module_idx = 0

def replace(match):
    global fig_counter, module_idx
    caption = match.group(1).strip()
    files = module_files[module_idx]
    module_idx += 1
    parts = []
    for f in files:
        fig_counter += 1
        if len(files) == 2 and f == files[1]:
            cap = '设备状态记录页列表状态，含设备状态记录列表表格。'
        else:
            cap = caption
        parts.append(f'![图 7-{fig_counter} {cap}](screenshots/{f})')
    return '\n'.join(parts)

new_text, count = pattern.subn(replace, text)
md_path.write_text(new_text, encoding='utf-8')
print(f'Replaced {count} placeholders, total images: {fig_counter}')
print(f'Remaining placeholders: {new_text.count("截图预留")}')
