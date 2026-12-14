# -*- coding: utf-8 -*-
"""批量截图：Edge 无头模式截取各功能页面（先经种子页写入会话凭证再跳转）"""
import subprocess
import time
from pathlib import Path

ROOT = Path(r'D:\Desktop\软著\12.11\三知三晓师资匹配与约课排课系统')
STATIC = ROOT / 'app' / 'static'
OUT = ROOT / '软件著作权申请资料' / '截图'
OUT.mkdir(parents=True, exist_ok=True)

TOKEN = '27552478b2aa4bd89a153dbda8fe765d'

pages = [
    ('登录-登录页.png', '/login.html', None),
    ('首页看板-统计卡片.png', '/home.html', 'home'),
    ('教师资源库-教师列表.png', '/jiaoshi.html', 'jiaoshi'),
    ('标签体系-标签列表.png', '/biaoqian.html', 'biaoqian'),
    ('学员管理-学员列表.png', '/xueyuan.html', 'xueyuan'),
    ('需求发布-需求列表.png', '/xuqiu.html', 'xuqiu'),
    ('试听预约-试听列表.png', '/tingshi.html', 'tingshi'),
    ('教师时段库存-时段列表.png', '/shiduan.html', 'shiduan'),
    ('约课管理-约课列表.png', '/yueke.html', 'yueke'),
    ('候补排队-候补列表.png', '/houbi.html', 'houbi'),
    ('课时核销-核销列表.png', '/hesuan.html', 'hesuan'),
    ('上课提醒-提醒列表.png', '/tixing.html', 'tixing'),
    ('双向评价-评价列表.png', '/pingjia.html', 'pingjia'),
    ('信用分管理-信用分列表.png', '/xinyong.html', 'xinyong'),
    ('教师对比-对比页.png', '/duibi.html', 'duibi'),
    ('履约调度-履约列表.png', '/diaodu.html', 'diaodu'),
    ('数据报表-报表页.png', '/report.html', 'report'),
]

edge = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

for fname, target, key in pages:
    seed = STATIC / ('_seed_%s.html' % key) if key else None
    if seed is not None:
        seed.write_text(
            '<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>'
            '<script>localStorage.setItem("sanzhi_token", "%s");'
            'location.href = "%s";</script></body></html>' % (TOKEN, target),
            encoding='utf-8')
        url = '/_seed_%s.html' % key
    else:
        url = target
    out_path = OUT / fname
    cmd = [edge, '--headless=new', '--disable-gpu', '--hide-scrollbars',
           '--window-size=1440,900', '--virtual-time-budget=8000',
           '--screenshot=%s' % str(out_path), 'http://127.0.0.1:8080' + url]
    subprocess.run(cmd, capture_output=True, timeout=60)
    time.sleep(1)
    if seed is not None:
        seed.unlink(missing_ok=True)
    size = out_path.stat().st_size if out_path.exists() else 0
    print('%s -> %d bytes' % (fname, size))
