/* 税务信息管理 */

window.chongxinJiaZai_shuiwu = function () {
  var canshu = 'shui_zhong=' +
    encodeURIComponent(document.getElementById('sw-zhongzi').value.trim()) +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/shuiwu/list?' + canshu).then(function (r) {
    var lieBiao = ['ID', '税种', '税率', '适用范围', '生效日期'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="6" class="kongxu">还没有税务信息</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr id="tr_' + x.id + '">' +
        '<td>' + x.id + '</td><td>' + x.shui_zhong + '</td>' +
        '<td>' + x.shui_lv_display + '</td><td>' +
        (x.shi_yong_fan_wei || '-') + '</td><td>' + x.sheng_xiao_ri_qi +
        '</td>' +
        '<td><button class="anniu haibg" onclick="kaixiu_genggai_shuiwu(' +
        x.id + ')">编辑</button> ' +
        '<button class="anniu quxiao" onclick="shanchu_shuiwu(' +
        x.id + ')">删除</button></td></tr>';
    });
    document.getElementById('sw-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '<th>操作</th></tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function kaixiu_tianjia_shuiwu() {
  kaixianMotaichuang('新增税务信息', [
    {name: 'shui_zhong', label: '税种名称', xuyao: true},
    {name: 'shui_lv', label: '税率（如 0.06）', type: 'number',
     value: '0.06', xuyao: true},
    {name: 'shi_yong_fan_wei', label: '适用范围'},
    {name: 'sheng_xiao_ri_qi', label: '生效日期', type: 'date',
     value: '2026-01-01', xuyao: true},
  ], '/shuiwu/add');
}

function kaixiu_genggai_shuiwu(id) {
  jiaoHun('/shuiwu/list?ye=1&da_xiao=100').then(function (r) {
    var x = null;
    r.lie_biao.forEach(function (t) {
      if (t.id === id) x = t;
    });
    if (!x) return;
    kaixianMotaichuang('编辑税务信息', [
      {name: 'shui_zhong', label: '税种名称', value: x.shui_zhong,
       xuyao: true},
      {name: 'shui_lv', label: '税率', value: x.shui_lv, type: 'number',
       xuyao: true},
      {name: 'shi_yong_fan_wei', label: '适用范围',
       value: x.shi_yong_fan_wei},
      {name: 'sheng_xiao_ri_qi', label: '生效日期', value: x.sheng_xiao_ri_qi,
       type: 'date', xuyao: true},
    ], '/shuiwu/update?id=' + id);
  });
}

function shanchu_shuiwu(id) {
  querenShanchu('确定删除这条税务信息吗？',
    '/shuiwu/shan_chu?id=' + id);
}

function daoShuiwuYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="sw-zhongzi" placeholder="税种名称">';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_shuiwu()">查询</button>';
  html += '<button class="anniu caigreen" onclick="kaixiu_tianjia_shuiwu()">新增税务信息</button>';
  html += '</div>';
  html += '<div id="sw-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_shuiwu();
}

window.page_shuiwu = window['daoshuiwu.ToUpper()huiwuYe'] || null;

window.page_shuiwu = daoShuiwuYe;
window.reload_shuiwu = chongxinJiaZai_shuiwu;
