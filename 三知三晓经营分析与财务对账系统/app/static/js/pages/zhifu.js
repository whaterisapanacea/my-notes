/* 支付流水 */

window.chongxinJiaZai_zhifu = function () {
  var canshu = 'liushui_hao=' +
    encodeURIComponent(document.getElementById('zf-liushuihao').value.trim()) +
    '&dingdan_hao=' +
    encodeURIComponent(document.getElementById('zf-dingdanhao').value.trim()) +
    '&zhifu_fangshi=' + document.getElementById('zf-fangshi').value +
    '&kaishi=' + document.getElementById('zf-kaishi').value +
    '&jieshu=' + document.getElementById('zf-jieshu').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/zhifu/list?' + canshu).then(function (r) {
    var lieBiao = ['流水号', '订单号', '支付方式', '金额', '支付时间', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="6" class="kongxu">这个条件下还没有支付流水</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      var dd = x.dingdan || {};
      body += '<tr><td>' + x.liushui_hao + '</td>' +
        '<td>' + (dd.dingdan_hao || '-') + '</td>' +
        '<td>' + x.zhifu_fangshi + '</td><td>' + x.jin_e +
        '</td><td>' + x.zhifu_shijian + '</td>' +
        '<td>' + x.zhuang_tai + '</td></tr>';
    });
    document.getElementById('zf-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
  jiaoHun('/zhifu/tongji?' + canshu).then(function (r) {
    var g = document.getElementById('zf-huizong');
    var html = '<div class="huizong-gedan">' +
      '<div class="gedan"><div class="bizi">' + r.zong_jin_e +
      '</div><div class="mingcheng">支付总额</div></div>' +
      '<div class="gedan"><div class="bizi">' + r.zong_bi_shu +
      '</div><div class="mingcheng">支付笔数</div></div></div>';
    if (r.lie_biao.length) {
      html += '<table class="biao"><thead><tr><th>支付方式</th>' +
        '<th>笔数</th><th>金额</th></tr></thead><tbody>';
      r.lie_biao.forEach(function (x) {
        html += '<tr><td>' + x.zhifu_fangshi + '</td><td>' +
          x.bi_shu + '</td><td>' + x.jin_e_sum + '</td></tr>';
      });
      html += '</tbody></table>';
    }
    g.innerHTML = html;
  });
};

function daoZhifuYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="zf-liushuihao" placeholder="流水号">';
  html += '<input type="text" id="zf-dingdanhao" placeholder="订单号">';
  html += '<select id="zf-fangshi"><option value="">全部方式</option>' +
    '<option value="微信">微信</option><option value="支付宝">支付宝</option>' +
    '<option value="银行转账">银行转账</option><option value="现金">现金</option>' +
    '</select>';
  html += '<input type="date" id="zf-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="zf-jieshu" value="2026-04-30">';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_zhifu()">查询</button>';
  html += '</div>';
  html += '<div id="zf-huizong"></div>';
  html += '<div id="zf-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_zhifu();
}

window.page_zhifu = window['daozhifu.ToUpper()hifuYe'] || null;

window.page_zhifu = daoZhifuYe;
window.reload_zhifu = chongxinJiaZai_zhifu;
