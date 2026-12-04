/* 渠道管理 */

window.chongxinJiaZai_qudao = function () {
  var mingCheng = document.getElementById('qd-mingcheng').value.trim();
  var leiBie = document.getElementById('qd-leibie').value;
  var canshu = 'ming_cheng=' + encodeURIComponent(mingCheng) +
    '&lei_bie=' + leiBie + '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/qudao/list?' + canshu).then(function (r) {
    var lieBiao = ['ID', '渠道名称', '渠道类型', '备注'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="5" class="kongxu">还没有渠道，先添加一个</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr id="tr_' + x.id + '">' +
        '<td>' + x.id + '</td><td>' + x.ming_cheng + '</td>' +
        '<td>' + (x.lei_bie || '-') + '</td>' +
        '<td>' + (x.bei_zhu || '-') + '</td>' +
        '<td><button class="anniu haibg" onclick="kaixiu_genggai_qudao(' +
        x.id + ')">编辑</button> ' +
        '<button class="anniu quxiao" onclick="shanchu_qudao(' +
        x.id + ',\'' + x.ming_cheng + '\')">删除</button></td></tr>';
    });
    document.getElementById('qd-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '<th>操作</th></tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function kaixiu_tianjia_qudao() {
  kaixianMotaichuang('新增渠道', [
    {name: 'ming_cheng', label: '渠道名称', xuyao: true},
    {name: 'lei_bie', label: '渠道类型'},
    {name: 'bei_zhu', label: '备注'},
  ], '/qudao/add');
}

function kaixiu_genggai_qudao(id) {
  jiaoHun('/qudao/list?ye=1&da_xiao=100').then(function (r) {
    var x = null;
    r.lie_biao.forEach(function (t) {
      if (t.id === id) x = t;
    });
    if (!x) return;
    kaixianMotaichuang('编辑渠道', [
      {name: 'ming_cheng', label: '渠道名称', value: x.ming_cheng,
       xuyao: true},
      {name: 'lei_bie', label: '渠道类型', value: x.lei_bie},
      {name: 'bei_zhu', label: '备注', value: x.bei_zhu},
    ], '/qudao/update?id=' + id);
  });
}

function shanchu_qudao(id, mingCheng) {
  querenShanchu('确定删除渠道「' + mingCheng + '」吗？有关联订单的渠道不能删除。',
    '/qudao/shan_chu?id=' + id);
}

function daoQudaoYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="qd-mingcheng" placeholder="渠道名称">';
  html += '<select id="qd-leibie"><option value="">全部类型</option>' +
    '<option value="线下">线下</option><option value="转介绍">转介绍</option>' +
    '<option value="线上">线上</option></select>';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_qudao()">查询</button>';
  html += '<button class="anniu caigreen" onclick="kaixiu_tianjia_qudao()">新增渠道</button>';
  html += '</div>';
  html += '<div id="qd-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_qudao();
}

window.page_qudao = window['daoqudao.ToUpper()udaoYe'] || null;

window.page_qudao = daoQudaoYe;
window.reload_qudao = chongxinJiaZai_qudao;
