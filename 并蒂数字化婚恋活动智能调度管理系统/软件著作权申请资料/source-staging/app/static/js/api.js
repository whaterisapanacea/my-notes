// 接口封装：统一带 token、统一提示，页面只关心业务
const TOKEN_KEY = 'bingeri_token';

function getToken() {
  return localStorage.getItem(TOKEN_KEY) || '';
}

function setToken(t) {
  localStorage.setItem(TOKEN_KEY, t);
}

function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

async function call(url, options) {
  options = options || {};
  options.headers = options.headers || {};
  options.headers['Authorization'] = 'Bearer ' + getToken();
  options.headers['Content-Type'] = 'application/json';
  if (options.body && typeof options.body !== 'string') {
    options.body = JSON.stringify(options.body);
  }
  let r;
  try {
    r = await fetch(url, options);
  } catch (e) {
    showMsg('网络开小差了，等会儿再试', false);
    return { ok: false, msg: '网络错误' };
  }
  return await r.json();
}

function showMsg(text, good) {
  let bar = document.getElementById('msgbar');
  if (!bar) {
    bar = document.createElement('div');
    bar.id = 'msgbar';
    bar.className = 'msg-bar';
    document.body.appendChild(bar);
  }
  bar.textContent = text;
  bar.className = 'msg-bar show ' + (good ? 'good' : 'bad');
  setTimeout(() => { bar.className = 'msg-bar'; }, 2600);
}

// 表格单元格辅助
function tag(cls, text) {
  return '<span class="tag ' + cls + '">' + text + '</span>';
}

function zhuangTaiTag(v) {
  const map = {
    weikaishi: ['gray', '未开始'],
    baoming: ['pink', '报名中'],
    jinxingzhong: ['orange', '进行中'],
    yijieshu: ['green', '已结束'],
    daishenqing: ['gray', '待审核'],
    paipanZhong: ['orange', '排期中'],
    paipanWancheng: ['pink', '已排定'],
    yiJieChu: ['green', '已结束'],
    daishenhe: ['orange', '待审核'],
    tongguo: ['green', '已通过'],
    jujue: ['red', '已拒绝'],
    yi_qiandao: ['green', '已签到'],
    yi_quxiao: ['gray', '已撤销'],
  };
  const m = map[v] || ['gray', v];
  return tag(m[0], m[1]);
}

function shenHeTag(v) {
  return zhuangTaiTag(v);
}

function numText(v, unit) {
  if (v === null || v === undefined) return '-';
  return v + (unit || '');
}
