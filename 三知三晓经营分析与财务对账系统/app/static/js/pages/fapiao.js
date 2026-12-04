/* 发票管理 */

window.chongxinJiaZai_fapiao = function () {
  var canshu = 'fapiao_hao=' +
    encodeURIComponent(document.getElementById('fp-haohao').value.trim()) +
    '&dingdan_hao=' +
    encodeURIComponent(document.getElementById('fp-dingdanhao').value.trim()) +
    '&zhuang_tai=' + document.getElementById('fp-zhuangtai').value +
    '&kaishi=' + document.getElementById('fp-kaishi').value +
    '&jieshu=' + document.getElementById('fp-jieshu').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/fapiao/list?' + canshu).then(function (r) {
    var lieBiao = ['发票号', '订单号', '学员', '开票金额', '税率', '税额',
      '开票时间', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="8" class="kongxu">还没有开票记录</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr><td>' + x.fapiao_hao + '</td><td>' +
        (x.dingdan_hao || '-') + '</td><td>' + (x.xueyuan || '-') +
        '</td><td>' + x.kai_piao_jin_e + '</td><td>' +
        x.shui_lv_display + '</td><td>' + x.shui_e + '</td>' +
        '<td>' + x.kai_piao_shijian + '</td><td>' + x.zhuang_tai +
        '</td></tr>';
    });
    document.getElementById('fp-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function kaixiu_kaifapiao() {
  kaixianMotaichuang('开发票', [
    {name: 'dingdan_id', label: '订单ID', xuyao: true},
    {name: 'kai_piao_jin_e', label: '开票金额', type: 'number',
     xuyao: true},
    {name: 'shui_lv', label: '税率（如 0.06）', type: 'number',
     value: '0.06', xuyao: true},
  ], '/fapiao/add');
}

function shanchu_fapiao(id) {
  querenShanchu('确定删除这条开票记录吗？已开票的不能删。',
    '/fapiao/shan_chu?id=' + id);
}

function daoFapiaoYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="fp-haohao" placeholder="发票号">';
  html += '<input type="text" id="fp-dingdanhao" placeholder="订单号">';
  html += '<select id="fp-zhuangtai"><option value="">全部状态</option>' +
    '<option value="已开票">已开票</option><option value="未开票">未开票</option>' +
    '</select>';
  html += '<input type="date" id="fp-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="fp-jieshu" value="2026-04-30">';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_fapiao()">查询</button>';
  html += '<button class="anniu caigreen" onclick="kaixiu_kaifapiao()">开发票</button>';
  html += '</div>';
  html += '<div id="fp-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_fapiao();
}

window.page_fapiao = window['daofapiao.ToUpper()apiaoYe'] || null;

window.page_fapiao = daoFapiaoYe;
window.reload_fapiao = chongxinJiaZai_fapiao;
