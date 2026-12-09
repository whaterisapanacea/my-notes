// 通用接口调用与页面工具，各页面共用

async function api(url, options) {
  options = options || {};
  options.headers = options.headers || {};
  if (options.body && typeof options.body !== "string" &&
      !(options.body instanceof FormData)) {
    options.body = JSON.stringify(options.body);
    options.headers["Content-Type"] = "application/json";
  }
  var resp = await fetch(url, options);
  var data = null;
  try { data = await resp.json(); } catch (e) { data = null; }
  if (!resp.ok) {
    var msg = (data && data.msg) || ("请求失败（" + resp.status + "）");
    toast(msg, true);
    throw new Error(msg);
  }
  if (data && data.ok === false) {
    toast(data.msg || "操作失败", true);
    throw new Error(data.msg || "操作失败");
  }
  return data;
}

function toast(msg, isErr) {
  var box = document.getElementById("toast");
  if (!box) {
    box = document.createElement("div");
    box.id = "toast";
    box.className = "toast";
    document.body.appendChild(box);
  }
  box.textContent = msg;
  box.className = "toast show" + (isErr ? " err" : "");
  clearTimeout(box._timer);
  box._timer = setTimeout(function () {
    box.className = "toast" + (isErr ? " err" : "");
  }, 2600);
}

function qs(obj) {
  // 拼查询串，跳过空值
  var parts = [];
  for (var k in obj) {
    if (obj[k] !== "" && obj[k] !== null && obj[k] !== undefined) {
      parts.push(encodeURIComponent(k) + "=" + encodeURIComponent(obj[k]));
    }
  }
  return parts.length ? ("?" + parts.join("&")) : "";
}

function pagerHtml(total, ye, daXiao, onPage) {
  // 分页条：上一页/下一页 + 页码
  var pages = Math.max(1, Math.ceil(total / daXiao));
  var html = "<span>共 " + total + " 条</span>";
  html += '<button class="btn btn-sm" data-p="' + (ye - 1) + '"' +
    (ye <= 1 ? " disabled" : "") + ">上一页</button>";
  var start = Math.max(1, ye - 2);
  var end = Math.min(pages, start + 4);
  start = Math.max(1, end - 4);
  for (var i = start; i <= end; i++) {
    html += '<button class="btn btn-sm' + (i === ye ? " btn-primary" : "") +
      '" data-p="' + i + '">' + i + "</button>";
  }
  html += '<button class="btn btn-sm" data-p="' + (ye + 1) + '"' +
    (ye >= pages ? " disabled" : "") + ">下一页</button>";
  var box = document.createElement("div");
  box.className = "pager";
  box.innerHTML = html;
  box.addEventListener("click", function (e) {
    var p = e.target.getAttribute("data-p");
    if (!p || p < 1) return;
    onPage(parseInt(p));
  });
  var old = document.querySelector(".pager");
  if (old) old.remove();
  var holder = document.querySelector(".content") ||
    document.querySelector(".hall-card");
  if (holder) holder.appendChild(box);
}

function badge(text, type) {
  return '<span class="badge badge-' + (type || "gray") + '">' +
    text + "</span>";
}

function statusBadge(status) {
  var map = {
    "草稿": "gray", "已发布": "blue", "进行中": "green",
    "已结束": "dark", "已取消": "red",
    "待审核": "gold", "通过": "green", "驳回": "red", "作废": "gray",
    "未签到": "gray", "已签到": "green", "已作废": "red",
    "已推送": "blue", "已作废通知": "gray"
  };
  return badge(status, map[status] || "gray");
}

function openModal(id) {
  document.getElementById(id).classList.add("show");
}
function closeModal(id) {
  document.getElementById(id).classList.remove("show");
}

function fmtSize(bytes) {
  if (!bytes) return "—";
  if (bytes < 1024) return bytes + " B";
  if (bytes < 1048576) return (bytes / 1024).toFixed(1) + " KB";
  return (bytes / 1048576).toFixed(1) + " MB";
}

// 侧边栏菜单图标，线条风格的 SVG
function icon(name) {
  var paths = {
    tongji: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    huodong: '<rect x="3" y="5" width="18" height="16" rx="2"/>' +
      '<path d="M3 10h18M8 3v4M16 3v4"/>',
    baoming: '<rect x="3" y="5" width="18" height="14" rx="2"/>' +
      '<path d="M3 7l9 6 9-6"/>',
    canhui: '<rect x="4" y="4" width="16" height="16" rx="2"/>' +
      '<path d="M8 12l3 3 5-6"/>',
    search: '<circle cx="11" cy="11" r="7"/>' +
      '<path d="M21 21l-4.3-4.3"/>',
    baobiao: '<path d="M6 2h9l4 4v16H6z"/>' +
      '<path d="M15 2v4h4M9 13h6M9 17h6"/>',
    tongzhi: '<path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>' +
      '<path d="M13.73 21a2 2 0 0 1-3.46 0"/>',
    fujian: '<path d="M21 11l-9-6v16l9-6z"/>' +
      '<path d="M12 5v16"/>',
    fenlei: '<path d="M21 12l-9 9-9-9V3h18z"/>' +
      '<path d="M12 7v10"/>',
    moban: '<rect x="4" y="3" width="16" height="18" rx="2"/>' +
      '<path d="M8 8h8M8 12h8M8 16h5"/>',
    yonghu: '<circle cx="12" cy="8" r="4"/>' +
      '<path d="M4 21c0-4 4-7 8-7s8 3 8 7"/>'
  };
  return '<svg class="ico" viewBox="0 0 24 24" fill="none" ' +
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" ' +
    'stroke-linejoin="round">' + (paths[name] || "") + "</svg>";
}

// 后台侧边栏：按角色渲染菜单
async function renderSidebar(activeKey) {
  var menus = await api("/yonghu/menu");
  var html = '<div class="logo"><b>捷径商协数字化活动运营发布系统</b></div>' +
    "<nav>";
  menus.forEach(function (m) {
    html += '<a href="/static/admin/' + m.key +
      '.html"' + (m.key === activeKey ? ' class="active"' : "") + ">" +
      icon(m.key) + '<span class="t">' + m.name + "</span></a>";
  });
  html += "</nav>";
  html += '<div class="userbox"><div class="name" id="sbName"></div>' +
    '<div class="role" id="sbRole"></div>' +
    '<button class="btn btn-sm sb-logout" onclick="logout()">' +
    "退出登录</button></div>";
  var box = document.getElementById("sidebar");
  if (box) box.innerHTML = html;
  try {
    var user = await api("/denglu/check");
    document.getElementById("sbName").textContent = user.user.ming_cheng;
    document.getElementById("sbRole").textContent = user.user.role;
  } catch (e) {}
}

async function logout() {
  await api("/denglu/logout", { method: "POST" });
  location.href = "/static/index.html";
}

// 未登录跳登录页
async function requireLogin() {
  try {
    var data = await api("/denglu/check");
    return data.user;
  } catch (e) {
    location.href = "/static/index.html";
    return null;
  }
}

// 详情键值块，审核和详情弹窗里反复用
function kvBlock(pairs) {
  var html = '<dl class="kv-list">';
  pairs.forEach(function (p) {
    html += "<dt>" + p[0] + "</dt><dd>" + p[1] + "</dd>";
  });
  return html + "</dl>";
}

// ---------- 日期框占位：原生文字透明，span 镜像显示 ----------
// 空值显示「年/月/日」，有值把 - 换成 /；避免浏览器默认 yyyy/mm/日 重影
// 输入框外套一层相对定位的包裹层，占位 span 挂在包裹层里，
// 保证 span 永远贴着输入框，不会跑到页面其它位置
function fixDateInput(input) {
  if (input._dateFixed) return;
  input._dateFixed = true;
  var wrap = document.createElement("span");
  wrap.className = "date-wrap";
  input.parentNode.insertBefore(wrap, input);
  wrap.appendChild(input);
  input.style.color = "transparent";
  input.style.caretColor = "#2A2622";
  var ph = document.createElement("span");
  ph.className = "date-ph";
  wrap.appendChild(ph);
  function sync() {
    var v = input.value;
    ph.textContent = v ? v.replace(/-/g, "/") : "年/月/日";
  }
  input.addEventListener("input", sync);
  input.addEventListener("change", sync);
  sync();
}

function fixDateInputs(root) {
  var scope = root || document;
  var nodes = scope.querySelectorAll('input[type="date"]');
  for (var i = 0; i < nodes.length; i++) {
    fixDateInput(nodes[i]);
  }
}

// 页面脚本加载完时统一处理日期框
fixDateInputs();
