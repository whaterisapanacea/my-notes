/* 校区管理 */

window.chongxinJiaZai_xiaoqu = function () {
  var mingCheng = document.getElementById('xq-mingcheng').value.trim();
  var zhuangTai = document.getElementById('xq-zhuangtai').value;
  var canshu = 'ming_cheng=' + encodeURIComponent(mingCheng) +
    '&zhuang_tai=' + zhuangTai + '&ye=' + dangQianYeGlobal +
    '&da_xiao=10';
  jiaoHun('/xiaoqu/list?' + canshu).then(function (r) {
    var lieBiao = ['ID', '校区名称', '地址', '联系人', '电话', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="7" class="kongxu">还没有校区，先添加一个</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr id="tr_' + x.id + '">' +
        '<td>' + x.id + '</td><td>' + x.ming_cheng + '</td>' +
        '<td>' + (x.di_zhi || '-') + '</td>' +
        '<td>' + (x.lian_xi_ren || '-') + '</td>' +
        '<td>' + x.dian_hua + '</td>' +
        '<td>' + x.zhuang_tai + '</td>' +
        '<td><button class="anniu haibg" onclick="kaixiu_genggai_xiaoqu(' +
        x.id + ')">编辑</button> ' +
        '<button class="anniu quxiao" onclick="shanchu_xiaoqu(' +
        x.id + ',\'' + x.ming_cheng + '\')">删除</button></td></tr>';
    });
    document.getElementById('xq-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '<th>操作</th></tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function kaixiu_tianjia_xiaoqu() {
  kaixianMotaichuang('新增校区', [
    {name: 'ming_cheng', label: '校区名称', xuyao: true},
    {name: 'di_zhi', label: '地址'},
    {name: 'lian_xi_ren', label: '联系人'},
    {name: 'dian_hua', label: '联系电话', xuyao: true},
    {name: 'zhuang_tai', label: '状态', type: 'select',
     options: [{value: '启用', label: '启用'},
               {value: '停用', label: '停用'}]},
  ], '/xiaoqu/add');
}

function kaixiu_genggai_xiaoqu(id) {
  jiaoHun('/xiaoqu/list?ye=1&da_xiao=100').then(function (r) {
    var x = null;
    r.lie_biao.forEach(function (t) {
      if (t.id === id) x = t;
    });
    if (!x) return;
    kaixianMotaichuang('编辑校区', [
      {name: 'ming_cheng', label: '校区名称', value: x.ming_cheng,
       xuyao: true},
      {name: 'di_zhi', label: '地址', value: x.di_zhi},
      {name: 'lian_xi_ren', label: '联系人', value: x.lian_xi_ren},
      {name: 'dian_hua', label: '联系电话', value: x.dian_hua,
       xuyao: true},
      {name: 'zhuang_tai', label: '状态', type: 'select', value: x.zhuang_tai,
       options: [{value: '启用', label: '启用'},
                 {value: '停用', label: '停用'}]},
    ], '/xiaoqu/update?id=' + id);
  });
}

function shanchu_xiaoqu(id, mingCheng) {
  querenShanchu('确定删除校区「' + mingCheng + '」吗？只有停用的校区才能删除。',
    '/xiaoqu/shan_chu?id=' + id);
}

function daoXiaoquYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="xq-mingcheng" placeholder="校区名称">';
  html += '<select id="xq-zhuangtai"><option value="">全部状态</option>' +
    '<option value="启用">启用</option><option value="停用">停用</option></select>';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_xiaoqu()">查询</button>';
  html += '<button class="anniu caigreen" onclick="kaixiu_tianjia_xiaoqu()">新增校区</button>';
  html += '</div>';
  html += '<div id="xq-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_xiaoqu();
}

window.page_xiaoqu = window['daoxiaoqu.ToUpper()iaoquYe'] || null;

window.page_xiaoqu = daoXiaoquYe;
window.reload_xiaoqu = chongxinJiaZai_xiaoqu;
