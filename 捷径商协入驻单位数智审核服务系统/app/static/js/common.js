/* 公共脚本：接口请求、提示、弹窗、导航、状态文案 */

const STATUS_TEXT = {
  daiShenHe: ['待审核', 'tag-gray'],
  shenHeZhong: ['审核中', 'tag-blue'],
  yiTongGuo: ['已通过', 'tag-green'],
  yiBoHui: ['已驳回', 'tag-red'],
  yiCheHui: ['已撤回', 'tag-amber'],
  yiRuCun: ['已入驻', 'tag-green'],
  yiTingYong: ['已停用', 'tag-gray'],
};

const LEIXING_TEXT = { qiYe: '企业', jiGou: '机构' };
const JIAOSE_TEXT = { admin: '管理员', reviewer: '审核员', applicant: '申请人' };

let CURRENT_USER = null;

async function api(url, options) {
  const opt = Object.assign({ credentials: 'same-origin' }, options);
  if (opt.body && typeof opt.body !== 'string') {
    opt.body = JSON.stringify(opt.body);
    opt.headers = Object.assign({ 'Content-Type': 'application/json' }, opt.headers);
  }
  const resp = await fetch(url, opt);
  if (resp.status === 401) {
    location.href = '/static/login.html';
    return null;
  }
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    const msg = data.detail || ('请求失败：' + resp.status);
    toast(msg, true);
    throw new Error(msg);
  }
  return data;
}

function toast(msg, isErr) {
  let box = document.getElementById('toast');
  if (!box) {
    box = document.createElement('div');
    box.id = 'toast';
    box.className = 'toast';
    document.body.appendChild(box);
  }
  box.textContent = msg;
  box.className = 'toast show' + (isErr ? ' err' : '');
  clearTimeout(box._timer);
  box._timer = setTimeout(() => { box.className = 'toast'; }, 2800);
}

function openModal(id) {
  document.getElementById(id).classList.add('show');
}

function closeModal(id) {
  document.getElementById(id).classList.remove('show');
}

function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function statusTag(code) {
  const item = STATUS_TEXT[code] || [code, 'tag-gray'];
  return '<span class="tag ' + item[1] + '">' + item[0] + '</span>';
}

function leixingText(code) {
  return LEIXING_TEXT[code] || code || '';
}

/* 日期选择：输入框里写「年/月/日」，点右侧日历图标弹出月历面板挑选 */
const CAL_STATE = {};

function datePickHTML(id, label) {
  return '<div class="field"><label>' + label + '</label>'
    + '<div class="date-pick" id="' + id + '-box">'
    + '<input id="' + id + '" class="date-text" type="text"'
    + ' placeholder="年/月/日" autocomplete="off">'
    + '<span class="date-ico" title="选择日期"'
    + ' onclick="toggleCalendar(\'' + id + '\')">'
    + '<svg viewBox="0 0 16 16" width="14" height="14" fill="none"'
    + ' stroke="currentColor" stroke-width="1.4" stroke-linecap="round">'
    + '<rect x="2" y="3.2" width="12" height="10.6" rx="1.4"></rect>'
    + '<path d="M2 6.6h12M5.4 1.8v2.6M10.6 1.8v2.6"></path></svg>'
    + '</span>'
    + '<div class="cal-pop" id="' + id + '-pop"></div>'
    + '</div></div>';
}

/* 把「2026年11月20日」「2026/11/20」「2026-11-20」都解析成数字 */
function dateParts(text) {
  const m = String(text || '').match(/(\d{4})\D*(\d{1,2})\D*(\d{1,2})/);
  if (!m) return null;
  const y = parseInt(m[1], 10);
  const mo = parseInt(m[2], 10);
  const d = parseInt(m[3], 10);
  if (mo < 1 || mo > 12) return null;
  // 按月份实际天数校验，2 月 31 日这种直接判无效
  if (d < 1 || d > new Date(y, mo, 0).getDate()) return null;
  return { y: y, m: mo, d: d };
}

function dateText(y, m, d) {
  return y + '年' + String(m).padStart(2, '0') + '月'
    + String(d).padStart(2, '0') + '日';
}

/* 取输入框里的日期，交给后端时统一成 年-月-日 */
function dateVal(id) {
  const el = document.getElementById(id);
  if (!el) return '';
  const text = el.value.trim();
  if (!text) return '';
  const p = dateParts(text);
  if (!p) {
    toast('日期请按 年/月/日 填写，或点日历图标选择', true);
    return '';
  }
  return p.y + '-' + String(p.m).padStart(2, '0') + '-'
    + String(p.d).padStart(2, '0');
}

function closeCalendars() {
  const list = document.querySelectorAll('.cal-pop.show');
  for (let i = 0; i < list.length; i++) {
    list[i].classList.remove('show');
  }
}

function toggleCalendar(id) {
  const pop = document.getElementById(id + '-pop');
  if (!pop) return;
  const wasOpen = pop.classList.contains('show');
  closeCalendars();
  if (wasOpen) return;
  const input = document.getElementById(id);
  const now = new Date();
  const cur = dateParts(input.value) || {
    y: now.getFullYear(), m: now.getMonth() + 1, d: now.getDate(),
  };
  CAL_STATE[id] = { y: cur.y, m: cur.m, d: cur.d };
  renderCalendar(id);
  pop.classList.add('show');
}

function renderCalendar(id) {
  const st = CAL_STATE[id];
  const pop = document.getElementById(id + '-pop');
  const now = new Date();
  const thisYear = now.getFullYear();
  // 年份范围：当前年份往前、往后各 60 年
  let yearOpts = '';
  for (let i = thisYear - 60; i <= thisYear + 60; i++) {
    yearOpts += '<option value="' + i + '"'
      + (i === st.y ? ' selected' : '') + '>' + i + '年</option>';
  }
  let monthOpts = '';
  for (let i = 1; i <= 12; i++) {
    monthOpts += '<option value="' + i + '"'
      + (i === st.m ? ' selected' : '') + '>' + i + '月</option>';
  }
  // 当月 1 号是周几，周一排第一列
  const firstWeek = (new Date(st.y, st.m - 1, 1).getDay() + 6) % 7;
  const dayCount = new Date(st.y, st.m, 0).getDate();
  let cells = '';
  for (let i = 0; i < firstWeek; i++) {
    cells += '<span class="cal-cell cal-empty"></span>';
  }
  for (let d = 1; d <= dayCount; d++) {
    const isToday = st.y === now.getFullYear()
      && st.m === now.getMonth() + 1 && d === now.getDate();
    cells += '<span class="cal-cell' + (d === st.d ? ' on' : '')
      + (isToday ? ' today' : '') + '" onclick="pickDate(\''
      + id + '\',' + d + ')">' + d + '</span>';
  }
  pop.innerHTML = '<div class="cal-head">'
    + '<span class="cal-nav" onclick="moveMonth(\'' + id + '\',-1)">‹</span>'
    + '<select class="cal-sel" onchange="setCal(\'' + id + '\',\'y\',this.value)">'
    + yearOpts + '</select>'
    + '<select class="cal-sel" onchange="setCal(\'' + id + '\',\'m\',this.value)">'
    + monthOpts + '</select>'
    + '<span class="cal-nav" onclick="moveMonth(\'' + id + '\',1)">›</span>'
    + '</div>'
    + '<div class="cal-week"><span>一</span><span>二</span><span>三</span>'
    + '<span>四</span><span>五</span><span>六</span><span>日</span></div>'
    + '<div class="cal-grid">' + cells + '</div>'
    + '<div class="cal-foot"><a onclick="pickToday(\'' + id + '\')">今天</a>'
    + '<a onclick="clearDate(\'' + id + '\')">清空</a></div>';
}

function setCal(id, part, value) {
  CAL_STATE[id][part] = parseInt(value, 10);
  renderCalendar(id);
}

function moveMonth(id, step) {
  const st = CAL_STATE[id];
  let y = st.y;
  let m = st.m + step;
  if (m < 1) { m = 12; y--; }
  if (m > 12) { m = 1; y++; }
  st.y = y;
  st.m = m;
  renderCalendar(id);
}

function pickDate(id, d) {
  const st = CAL_STATE[id];
  document.getElementById(id).value = dateText(st.y, st.m, d);
  closeCalendars();
}

function pickToday(id) {
  const now = new Date();
  document.getElementById(id).value = dateText(
    now.getFullYear(), now.getMonth() + 1, now.getDate());
  closeCalendars();
}

function clearDate(id) {
  document.getElementById(id).value = '';
  closeCalendars();
}

/* 点页面其他地方收起日历面板 */
document.addEventListener('click', function (e) {
  if (!e.target.closest || !e.target.closest('.date-pick')) {
    closeCalendars();
  }
});

/* 时间统一显示为 年/月/日 */
function fmtTime(s) {
  if (!s) return '';
  return String(s).replace(/-/g, '/');
}

/* 图标：内联 SVG，不用 emoji */
const ICONS = {
  list: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></svg>',
  check: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg>',
  archive: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="20" height="5" rx="1"/><path d="M4 9v9a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9"/><path d="M10 13h4"/></svg>',
  history: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3v5h5"/><path d="M3.05 13A9 9 0 1 0 6 5.3L3 8"/><path d="M12 7v5l4 2"/></svg>',
  chart: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3v18h18"/><path d="M7 14l4-4 3 3 5-6"/></svg>',
  doc: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/></svg>',
  user: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
  edit: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.1 2.1 0 0 1 3 3L12 15l-4 1 1-4z"/></svg>',
  upload: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M17 8l-5-5-5 5"/><path d="M12 3v12"/></svg>',
  empty: '<svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 8v13H3V8"/><path d="M1 3h22v5H1z"/><path d="M10 12h4"/></svg>',
  mark: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2"><path d="M12 2L2 7l10 5 10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>',
};

function navHTML(active) {
  const items = [
    ['index.html', 'chart', '统计看板'],
    ['dengji.html', 'list', '入驻申请'],
    ['shenHe.html', 'check', '多级审核'],
    ['dangAn.html', 'archive', '单位档案'],
    ['bianGeng.html', 'edit', '变更审批'],
    ['liShi.html', 'history', '操作历史'],
    ['taiZhang.html', 'doc', '台账导出'],
    ['quanXian.html', 'user', '权限管控'],
  ];
  // 申请人只看得到申请和自己的看板
  let shown = items;
  if (CURRENT_USER && CURRENT_USER.jiaoSe === 'applicant') {
    shown = items.filter(i => ['index.html', 'dengji.html'].indexOf(i[0]) >= 0);
  }
  let html = '';
  for (const [href, icon, text] of shown) {
    html += '<a href="' + href + '" class="' + (href === active ? 'active' : '') + '">'
      + ICONS[icon] + '<span>' + text + '</span></a>';
  }
  return html;
}

function buildLayout(active, title) {
  document.body.innerHTML =
    '<div class="layout">'
    + '<aside class="sidebar">'
    + '<div class="brand">'
    + '<div class="brand-mark">' + ICONS.mark + '</div>'
    + '<div><h1>捷径商协入驻单位<br>数智审核服务系统</h1>'
    + '<p>数字商协平台</p></div>'
    + '</div>'
    + '<nav>' + navHTML(active) + '</nav>'
    + '<div class="foot" id="side-foot"></div>'
    + '</aside>'
    + '<div class="main">'
    + '<div class="topbar"><h2>' + title + '</h2>'
    + '<div class="who"><span class="who-chip" id="top-who"></span>'
    + '<button class="btn btn-sm" onclick="logoutNow()">退出登录</button></div></div>'
    + '<div class="content">'
    + '<div class="page-head"><h1>' + title + '</h1></div>'
    + '<div id="page-content"></div>'
    + '</div></div>';
  document.getElementById('side-foot').textContent =
    (CURRENT_USER ? CURRENT_USER.xingMing : '') + ' · ' + JIAOSE_TEXT[CURRENT_USER.jiaoSe];
  document.getElementById('top-who').textContent =
    '你好，' + (CURRENT_USER ? CURRENT_USER.xingMing : '');
}

async function logoutNow() {
  await api('/logout', { method: 'POST' });
  location.href = '/static/login.html';
}

async function loadUser() {
  const data = await api('/userinfo');
  CURRENT_USER = data.user;
  return CURRENT_USER;
}
