/* 实收与课消差额核对 */

window.chongxinJiaZai_chae = function () {
  var canshu = 'dingdan_hao=' +
    encodeURIComponent(document.getElementById('ce-haohao').value.trim()) +
    '&kaishi=' + document.getElementById('ce-kaishi').value +
    '&jieshu=' + document.getElementById('ce-jieshu').value +
    '&zhuang_tai=' + document.getElementById('ce-zhuangtai').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/chae/list?' + canshu).then(function (r) {
    var lieBiao = ['核对号', '订单号', '学员', '实收', '课消', '差额', '核对日期', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="8" class="kongxu">这个条件下还没有核对记录</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr><td>' + x.cha_e_hao + '</td><td>' +
        (x.dingdan_hao || '-') + '</td><td>' + (x.xueyuan || '-') +
        '</td><td>' + x.shi_shou + '</td><td>' + x.ke_xiao +
        '</td><td>' + x.cha_e + '</td><td>' + x.he_xiao_ri_qi +
        '</td><td>' + x.zhuang_tai + '</td></tr>';
    });
    document.getElementById('ce-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function kaixiu_paiban_chae() {
  var kaishi = document.getElementById('ce-paiban-kaishi').value;
  var jieshu = document.getElementById('ce-paiban-jieshu').value;
  if (!kaishi || !jieshu) {
    showToast('请先选核对的起止日期', 'cuowu');
    return;
  }
  jiaoHun('/chae/paiban?kaishi=' + kaishi + '&jieshu=' + jieshu)
    .then(function (r) {
    if (!r.ok) {
      showToast(r.msg, 'cuowu');
      return;
    }
    var html = '<table class="biao"><thead><tr><th>订单号</th><th>实收</th>' +
      '<th>课消</th><th>差额</th><th>判断</th></tr></thead><tbody>';
    if (!r.lie_biao.length) {
      html += '<tr><td colspan="5" class="kongxu">这个区间没有订单</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      html += '<tr><td>' + x.dingdan_hao + '</td><td>' + x.shi_shou +
        '</td><td>' + x.ke_xiao + '</td><td>' + x.cha_e +
        '</td><td>' + x.zhuang_tai + '</td></tr>';
    });
    html += '</tbody></table>';
    kaixiangqing('差额核对结果（' + kaishi + ' 至 ' + jieshu + '）', html);
  });
}

function daoChaeYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="ce-haohao" placeholder="订单号">';
  html += '<input type="date" id="ce-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="ce-jieshu" value="2026-04-30">';
  html += '<select id="ce-zhuangtai"><option value="">全部状态</option>' +
    '<option value="一致">一致</option><option value="差额偏大">差额偏大</option>' +
    '<option value="正常">正常</option></select>';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_chae()">查询</button>';
  html += '</div>';
  html += '<div class="chaxun">';
  html += '<span>现算核对区间：</span>';
  html += '<input type="date" id="ce-paiban-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="ce-paiban-jieshu" value="2026-04-30">';
  html += '<button class="anniu caiorange" onclick="kaixiu_paiban_chae()">现算差额</button>';
  html += '</div>';
  html += '<div id="ce-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_chae();
}

window.page_chae = window['daochae.ToUpper()haeYe'] || null;

window.page_chae = daoChaeYe;
window.reload_chae = chongxinJiaZai_chae;
