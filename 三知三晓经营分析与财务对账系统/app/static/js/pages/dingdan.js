/* 订单流水 */

window.chongxinJiaZai_dingdan = function () {
  var canshu = 'dingdan_hao=' +
    encodeURIComponent(document.getElementById('dd-haohao').value.trim()) +
    '&xiaoqu_id=' + document.getElementById('dd-xiaoqu').value +
    '&kecheng_id=' + document.getElementById('dd-kecheng').value +
    '&qudao_id=' + document.getElementById('dd-qudao').value +
    '&kaishi=' + document.getElementById('dd-kaishi').value +
    '&jieshu=' + document.getElementById('dd-jieshu').value +
    '&zhuang_tai=' + document.getElementById('dd-zhuangtai').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/dingdan/list?' + canshu).then(function (r) {
    var lieBiao = ['订单号', '学员', '校区', '课程', '渠道', '金额', '下单时间', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="8" class="kongxu">这个条件下还没有订单</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr><td>' + x.dingdan_hao + '</td><td>' + (x.xueyuan || '-') +
        '</td><td>' + (x.xiaoqu_ming || '-') + '</td>' +
        '<td>' + (x.kecheng_ming || '-') + '</td>' +
        '<td>' + (x.qudao_ming || '-') + '</td><td>' + x.jin_e +
        '</td><td>' + x.xiaDan_shijian + '</td><td>' + x.zhuang_tai +
        '</td></tr>';
    });
    document.getElementById('dd-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
  jiaoHun('/dingdan/tongji?' + canshu).then(function (r) {
    var g = document.getElementById('dd-huizong');
    var html = '<div class="huizong-gedan">' +
      '<div class="gedan"><div class="bizi">' + r.zong_jin_e +
      '</div><div class="mingcheng">订单总额</div></div>' +
      '<div class="gedan"><div class="bizi">' + r.zong_shu +
      '</div><div class="mingcheng">订单数</div></div></div>';
    if (r.by_xiaoqu.length) {
      html += '<table class="biao"><thead><tr><th>校区</th><th>订单数</th>' +
        '<th>金额</th></tr></thead><tbody>';
      r.by_xiaoqu.forEach(function (x) {
        html += '<tr><td>' + (x.xiaoqu_id || '全部') + '</td><td>' +
          x.dan_shu + '</td><td>' + x.jin_e + '</td></tr>';
      });
      html += '</tbody></table>';
    }
    g.innerHTML = html;
  });
};

function daoDingdanYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="dd-haohao" placeholder="订单号">';
  html += '<select id="dd-xiaoqu"><option value="0">全部校区</option></select>';
  html += '<select id="dd-kecheng"><option value="0">全部课程</option></select>';
  html += '<select id="dd-qudao"><option value="0">全部渠道</option></select>';
  html += '<input type="date" id="dd-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="dd-jieshu" value="2026-04-30">';
  html += '<select id="dd-zhuangtai"><option value="">全部状态</option>' +
    '<option value="已支付">已支付</option></select>';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_dingdan()">查询</button>';
  html += '</div>';
  html += '<div id="dd-huizong"></div>';
  html += '<div id="dd-biao"></div>';
  document.getElementById('content').innerHTML = html;
  jiaoHun('/xiaoqu/list?ye=1&da_xiao=100').then(function (r) {
    var sel = document.getElementById('dd-xiaoqu');
    r.lie_biao.forEach(function (x) {
      sel.innerHTML += '<option value="' + x.id + '">' +
        x.ming_cheng + '</option>';
    });
  });
  jiaoHun('/kecheng/list?ye=1&da_xiao=100').then(function (r) {
    var sel = document.getElementById('dd-kecheng');
    r.lie_biao.forEach(function (x) {
      sel.innerHTML += '<option value="' + x.id + '">' +
        x.ming_cheng + '</option>';
    });
  });
  jiaoHun('/qudao/list?ye=1&da_xiao=100').then(function (r) {
    var sel = document.getElementById('dd-qudao');
    r.lie_biao.forEach(function (x) {
      sel.innerHTML += '<option value="' + x.id + '">' +
        x.ming_cheng + '</option>';
    });
  });
  chongxinJiaZai_dingdan();
}

window.page_dingdan = window['daodingdan.ToUpper()ingdanYe'] || null;

window.page_dingdan = daoDingdanYe;
window.reload_dingdan = chongxinJiaZai_dingdan;
