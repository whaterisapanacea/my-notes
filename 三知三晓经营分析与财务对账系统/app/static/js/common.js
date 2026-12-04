/* 三知三晓经营分析与财务对账系统 公共脚本 */

function jiaoHun(url) {
  // 统一请求封装：先看 content-type，CSV 之类非 JSON 响应不当 JSON 解析
  return fetch(url).then(function (r) {
    var ct = r.headers.get('content-type') || '';
    if (ct.indexOf('application/json') < 0) {
      return r.text().then(function (t) {
        return {ok: true, text: t};
      });
    }
    return r.json();
  }).catch(function (e) {
    showToast('请求失败：' + e.message, 'cuowu');
    throw e;
  });
}

function showToast(msg, leibie) {
  var t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast show ' + (leibie || 'chenggong');
  t.style.display = 'block';
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(function () {
    t.style.display = 'none';
  }, 2600);
}

function fenyeHtml(daiHou, dangQianYe, zong, daXiao) {
  // 分页条，总共不超过一页时就不显示翻页按钮
  var kong = zong <= daXiao;
  var html = '<div class="fenye"><span>共 ' + zong + ' 条</span>';
  if (!kong) {
    html += '<button onclick="huiSuoYe()"' +
      (dangQianYe <= 1 ? ' disabled' : '') + '>上一页</button>';
    html += '<span class="dangQianYe">' + dangQianYe + '</span>';
    html += '<button onclick="qianYiYe()"' +
      (dangQianYe * daXiao >= zong ? ' disabled' : '') + '>下一页</button>';
  }
  html += '</div>';
  return html;
}

var dangQianYeGlobal = 1;

function huiSuoYe() {
  dangQianYeGlobal = Math.max(1, dangQianYeGlobal - 1);
  if (window.chongxinJiaZai) window.chongxinJiaZai();
}

function qianYiYe() {
  dangQianYeGlobal = dangQianYeGlobal + 1;
  if (window.chongxinJiaZai) window.chongxinJiaZai();
}

function daoChuXing(rows, lieBiao) {
  if (!rows || !rows.length) return '';
  var head = lieBiao.map(function (l) {
    return '<th>' + l + '</th>';
  }).join('');
  var body = rows.map(function (r) {
    return '<tr>' + lieBiao.map(function (l) {
      return '<td>' + (r[l] === undefined || r[l] === null
        ? '' : r[l]) + '</td>';
    }).join('') + '</tr>';
  }).join('');
  return '<table class="biao"><thead><tr>' + head +
    '</tr></thead><tbody>' + body + '</tbody></table>';
}

function kaixianMotaichuang(title, fields, tijiaoUrl, banFa) {
  // fields: [{name, label, type, value, xuyao}]
  var f = document.getElementById('motaichuang-form');
  var html = '';
  fields.forEach(function (x) {
    html += '<div class="motaichuang-field"><label>' + x.label;
    if (x.xuyao) html += ' <span class="xuyao">*</span>';
    html += '</label>';
    if (x.type === 'select') {
      html += '<select id="f_' + x.name + '">';
      (x.options || []).forEach(function (o) {
        html += '<option value="' + o.value + '"' +
          (o.value === x.value ? ' selected' : '') + '>' +
          o.label + '</option>';
      });
      html += '</select>';
    } else if (x.type === 'date') {
      html += '<input type="date" id="f_' + x.name +
        '" value="' + (x.value || '') + '">';
    } else {
      html += '<input type="text" id="f_' + x.name +
        '" value="' + (x.value || '') + '">';
    }
    html += '</div>';
  });
  f.innerHTML = html;
  document.getElementById('motaichuang-title').textContent = title;
  document.getElementById('motaichuang').style.display = 'block';
  window._motaichuang = {fields: fields, tijiaoUrl: tijiaoUrl,
    banFa: banFa};
}

function guanbiMotaichuang() {
  document.getElementById('motaichuang').style.display = 'none';
}

function tijiaoMotaichuang() {
  var cfg = window._motaichuang;
  if (!cfg) return;
  var canshu = [];
  var ok = true;
  cfg.fields.forEach(function (x) {
    var v = document.getElementById('f_' + x.name).value.trim();
    if (x.xuyao && !v) {
      ok = false;
      showToast(x.label + '不能为空', 'cuowu');
      return;
    }
    if (x.type === 'number') {
      v = parseFloat(v) || 0;
    }
    canshu.push(v);
  });
  if (!ok) return;
  var url = cfg.tijiaoUrl + '?' + canshu.map(function (v, i) {
    return cfg.fields[i].name + '=' + encodeURIComponent(v);
  }).join('&');
  jiaoHun(url).then(function (r) {
    if (r.ok !== false) {
      showToast(r.msg || '操作成功');
      guanbiMotaichuang();
      if (window.chongxinJiaZai) window.chongxinJiaZai();
    } else {
      showToast(r.msg || '操作失败', 'cuowu');
    }
  });
}

function kaixiangqing(title, html) {
  document.getElementById('xiangqing-title').textContent = title;
  document.getElementById('xiangqing-neirong').innerHTML = html;
  document.getElementById('xiangqing-tankuang').style.display = 'block';
}

function guanbiXiangqing() {
  document.getElementById('xiangqing-tankuang').style.display = 'none';
}

function xuanZhongXing(id) {
  var rows = document.querySelectorAll('.biao tr.suoxuan');
  rows.forEach(function (r) {
    r.classList.remove('xuanzhong');
  });
  var tr = document.getElementById('tr_' + id);
  if (tr) tr.classList.add('xuanzhong');
}

function querenShanchu(msg, url) {
  if (!confirm(msg)) return;
  jiaoHun(url).then(function (r) {
    if (r.ok !== false) {
      showToast(r.msg || '已删除');
      if (window.chongxinJiaZai) window.chongxinJiaZai();
    } else {
      showToast(r.msg || '删除失败', 'cuowu');
    }
  });
}
