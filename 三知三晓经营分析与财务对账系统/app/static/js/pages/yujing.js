/* 异常指标预警 */

window.chongxinJiaZai_yujing = function () {
  var canshu = 'zhi_biao=' +
    encodeURIComponent(document.getElementById('yj-zhibiao').value.trim()) +
    '&yujing_deng_ji=' + document.getElementById('yj-dengji').value +
    '&kaishi=' + document.getElementById('yj-kaishi').value +
    '&jieshu=' + document.getElementById('yj-jieshu').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/yujing/list?' + canshu).then(function (r) {
    var lieBiao = ['预警号', '指标', '级别', '实际值', '阈值', '发现时间', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="7" class="kongxu">这个条件下还没有预警</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr id="tr_' + x.id + '">' +
        '<td>' + x.yujing_hao + '</td><td>' + x.zhi_biao + '</td>' +
        '<td>' + x.yujing_deng_ji + '</td><td>' + x.shi_ji_zhi +
        '</td><td>' + x.yu_zhi + '</td><td>' + x.fa_xian_shijian +
        '</td><td>' + x.zhuang_tai + '</td>' +
        '<td><button class="anniu haibg" onclick="biaojis_yujing(' +
        x.id + ')">标记已处理</button></td></tr>';
    });
    document.getElementById('yj-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '<th>操作</th></tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function biaojis_yujing(id) {
  querenShanchu('确定把这条预警标记为已处理？',
    '/yujing/mark?id=' + id);
}

function kaixiu_paiban_yujing() {
  var kaishi = document.getElementById('yj-paiban-kaishi').value;
  var jieshu = document.getElementById('yj-paiban-jieshu').value;
  if (!kaishi || !jieshu) {
    showToast('请先选预警的起止日期', 'cuowu');
    return;
  }
  jiaoHun('/yujing/paiban?kaishi=' + kaishi + '&jieshu=' + jieshu)
    .then(function (r) {
    if (!r.ok) {
      showToast(r.msg, 'cuowu');
      return;
    }
    var html = '';
    if (!r.yu_jing_list.length) {
      html = '<div class="kongxu" style="padding:20px;background:#fff;' +
        'border-radius:6px">这个区间没有扫出异常指标</div>';
    } else {
      r.yu_jing_list.forEach(function (x) {
        html += '<div class="huizong-gedan" style="margin-bottom:10px">' +
          '<div class="gedan' + (x.yujing_deng_ji === '高' ? ' caibg' : '') +
          '"><div class="bizi">' + x.zhi_biao + '</div>' +
          '<div class="mingcheng">' + x.yujing_deng_ji + '预警</div></div>' +
          '<div class="gedan"><div class="bizi">' + x.shi_ji_zhi +
          '</div><div class="mingcheng">实际值</div></div>' +
          '<div class="gedan"><div class="bizi">' + x.yu_zhi +
          '</div><div class="mingcheng">阈值</div></div></div>' +
          '<div style="color:#6b7280;font-size:13px;margin:-4px 0 12px">' +
          x.shuo_ming + '</div>';
      });
    }
    kaixiangqing('异常扫描结果（' + kaishi + ' 至 ' + jieshu + '）', html);
  });
}

function daoYujingYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="yj-zhibiao" placeholder="指标关键字">';
  html += '<select id="yj-dengji"><option value="">全部级别</option>' +
    '<option value="低">低</option><option value="高">高</option></select>';
  html += '<input type="date" id="yj-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="yj-jieshu" value="2026-04-30">';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_yujing()">查询</button>';
  html += '</div>';
  html += '<div class="chaxun">';
  html += '<span>异常扫描区间：</span>';
  html += '<input type="date" id="yj-paiban-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="yj-paiban-jieshu" value="2026-04-30">';
  html += '<button class="anniu caiorange" onclick="kaixiu_paiban_yujing()">扫描异常</button>';
  html += '</div>';
  html += '<div id="yj-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_yujing();
}

window.page_yujing = window['daoyujing.ToUpper()ujingYe'] || null;

window.page_yujing = daoYujingYe;
window.reload_yujing = chongxinJiaZai_yujing;
