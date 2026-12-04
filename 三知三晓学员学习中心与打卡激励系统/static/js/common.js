// 公共脚本：请求、表格、弹窗、分页都走这里，页面只配字段

let dangQianYe = 1;
const dangQianDaXiao = 10;

// 发 POST 请求并取 JSON
async function postJSON(url, body) {
  const r = await fetch(url, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body)
  });
  return await r.json();
}

// 发 GET 请求并取 JSON
async function chaoQuJSON(url) {
  const r = await fetch(url);
  return await r.json();
}

// 顶部提示条
function xianShiTiShi(ok, msg) {
  let div = document.getElementById('ti-shi');
  if (!div) {
    div = document.createElement('div');
    div.id = 'ti-shi';
    div.className = 'toast';
    document.body.appendChild(div);
  }
  div.textContent = msg;
  div.className = 'toast show' + (ok ? '' : ' cuo');
  clearTimeout(div._d);
  div._d = setTimeout(() => { div.className = 'toast'; }, 2400);
}

// 渲染表格并绑好每行的编辑、删除按钮
function huaBiaoGe(biaoMing, rows, cols, cfg) {
  const biao = document.getElementById(biaoMing);
  if (!rows || rows.length === 0) {
    biao.innerHTML = '<div class="kong-zhuang">还没有数据，点右上角按钮加一条</div>';
    return;
  }
  let html = '<table><thead><tr>';
  for (const c of cols) html += '<th>' + c.label + '</th>';
  html += '<th>操作</th></tr></thead><tbody>';
  for (const row of rows) {
    html += '<tr data-row="' + row.id + '">';
    for (const c of cols) {
      let v = row[c.k];
      if (v === null || v === undefined) v = '';
      if (c.type === 'number') v = Number(v).toFixed(c.dec || 0);
      if (c.render) v = c.render(row);
      html += '<td>' + v + '</td>';
    }
    html += '<td class="an-zuo"></td></tr>';
  }
  html += '</tbody></table>';
  biao.innerHTML = html;

  // 绑定动作按钮
  const trs = biao.querySelectorAll('tr[data-row]');
  rows.forEach((row, i) => {
    const cell = trs[i].querySelector('.an-zuo');
    if (cfg.onEdit) {
      const b = document.createElement('button');
      b.className = 'btn btn-ghost btn-sm';
      b.textContent = '编辑';
      b.onclick = () => cfg.onEdit(row);
      cell.appendChild(b);
      cell.appendChild(document.createTextNode(' '));
    }
    if (cfg.onDelete) {
      const b = document.createElement('button');
      b.className = 'btn btn-danger btn-sm';
      b.textContent = '删除';
      b.onclick = () => shanChuQueRen(cfg.url, row.id, cfg.onDelete(row));
      cell.appendChild(b);
    }
  });
}

// 分页条
function huaFanYe(total, reQiu) {
  const zongYe = Math.max(1, Math.ceil(total / dangQianDaXiao));
  const div = document.getElementById('fan-ye');
  if (!div) return;
  div._reQiu = reQiu;
  let html = '<span>共 ' + total + ' 条</span><span>';
  html += dangQianYe > 1
    ? '<button class="btn btn-ghost btn-sm" onclick="qieHuanYe(' +
      (dangQianYe - 1) + ')">上一页</button>'
    : '<button class="btn btn-ghost btn-sm" disabled>上一页</button>';
  html += ' 第 ' + dangQianYe + ' / ' + zongYe + ' 页 ';
  html += dangQianYe < zongYe
    ? '<button class="btn btn-ghost btn-sm" onclick="qieHuanYe(' +
      (dangQianYe + 1) + ')">下一页</button>'
    : '<button class="btn btn-ghost btn-sm" disabled>下一页</button>';
  html += '</span>';
  div.innerHTML = html;
}

function qieHuanYe(ye) {
  dangQianYe = ye;
  const div = document.getElementById('fan-ye');
  if (div && div._reQiu) div._reQiu();
}

// 打开表单弹窗，fields: [{k,label,type,options,required,ph}]
function daKaiMotaichuang(biaoTi, fields, onSubmit) {
  let div = document.getElementById('motai-chuang');
  if (!div) {
    div = document.createElement('div');
    div.id = 'motai-chuang';
    div.className = 'motai-chuang';
    document.body.appendChild(div);
  }
  let html = '<div class="motai-nei"><h3>' + biaoTi + '</h3>';
  for (const f of fields) {
    html += '<div class="zi-dan"><label>' + f.label +
      (f.required ? ' *' : '') + '</label>';
    if (f.type === 'select') {
      html += '<select id="f-' + f.k + '">';
      for (const o of (f.options || [])) {
        html += '<option value="' + o + '">' + o + '</option>';
      }
      html += '</select>';
    } else if (f.type === 'textarea') {
      html += '<textarea id="f-' + f.k + '" placeholder="' +
        (f.ph || '') + '"></textarea>';
    } else {
      html += '<input id="f-' + f.k + '" type="' + (f.type || 'text') +
        '" placeholder="' + (f.ph || '') + '">';
    }
    html += '</div>';
  }
  html += '<div class="motai-an">' +
    '<button class="btn btn-ghost" onclick="guanBiMotaichuang()">取消</button>' +
    '<button class="btn btn-main" id="motai-tijiao">确定</button></div></div>';
  div.innerHTML = html;
  div.className = 'motai-chuang show';
  // select 字段没带 options 的，弹窗打开时按字段名自动拉数据
  for (const f of fields) {
    if (f.type === 'select' && !f.options) {
      const url = /xueShengId$/.test(f.k) ? '/xuesheng/xuanze'
        : /keChengId$/.test(f.k) ? '/xuanzhe/kecheng' : null;
      if (!url) continue;
      (async () => {
        const data = await chaoQuJSON(url);
        const sel = document.getElementById('f-' + f.k);
        for (const it of (data.list || [])) {
          sel.appendChild(new Option(it.mingCheng, it.id));
        }
      })();
    }
  }
  div.querySelector('#motai-tijiao').onclick = async () => {
    const vals = {};
    for (const f of fields) {
      const el = document.getElementById('f-' + f.k);
      vals[f.k] = el.value.trim();
      if (f.required && vals[f.k] === '') {
        xianShiTiShi(false, f.label + '不能为空');
        return;
      }
    }
    await onSubmit(vals);
  };
}

function guanBiMotaichuang() {
  const div = document.getElementById('motai-chuang');
  if (div) div.className = 'motai-chuang';
}

// 删除前问一句
async function shanChuQueRen(url, id, mingCheng) {
  if (!confirm('确定删掉「' + mingCheng + '」吗？')) return;
  const r = await chaoQuJSON(url + '/delete?id=' + id);
  if (r.ok) {
    xianShiTiSh(true, '删好了');
    location.reload();
  } else {
    xianShiTiSh(false, r.msg || '删除失败');
  }
}

// 拉列表的标准流程：search 区 + 表格 + 分页
// cfg: {url, biaoMing, cols, editFields, onEdit(row), onDelete(row), reQiu()}
async function shuaXinQieDiu(cfg) {
  const qs = new URLSearchParams();
  for (const s of (cfg.search || [])) {
    const el = document.getElementById('s-' + s.k);
    if (el && el.value.trim() !== '') qs.set(s.k, el.value.trim());
  }
  qs.set('ye', dangQianYe);
  qs.set('daXiao', dangQianDaXiao);
  const data = await chaoQuJSON(cfg.url + '/list?' + qs.toString());
  if (!data || data.list === undefined) {
    xianShiTiSh(false, '查询失败，等会儿再试');
    return;
  }
  huaBiaoGe(cfg.biaoMing, data.list, cfg.cols, cfg);
  huaFanYe(data.total, () => shuaXinQieDiu(cfg));
}

// 填下拉框
async function tianXuanZe(selId, url, labelKey) {
  const data = await chaoQuJSON(url);
  const sel = document.getElementById(selId);
  if (!sel) return;
  for (const it of (data.list || [])) {
    const opt = document.createElement('option');
    opt.value = it.id;
    opt.textContent = labelKey ? it[labelKey] : it.mingCheng;
    sel.appendChild(opt);
  }
}
