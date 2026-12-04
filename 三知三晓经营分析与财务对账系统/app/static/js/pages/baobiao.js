/* 报表导出：选报表类型和区间，下载 CSV，并展示历史导出记录 */

function daoBaobiaoYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<select id="bb-leixing">';
  [['ying_shou', '营收明细表'], ['ke_xiao', '课消统计表'],
   ['zhifu', '支付流水表'], ['dingdan', '订单流水表'],
   ['chae', '差额核对表']
  ].forEach(function (x) {
    html += '<option value="' + x[0] + '">' + x[1] + '</option>';
  });
  html += '</select>';
  html += '<input type="date" id="bb-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="bb-jieshu" value="2026-04-30">';
  html += '<button class="anniu tijiao" onclick="daochu_baobiao()">导出 CSV</button>';
  html += '</div>';
  html += '<div id="bb-jilu"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_baobiao();
}

window.chongxinJiaZai_baobiao = function () {
  // 导出记录来自 /baobiao/jilu，返回 JSON
  jiaoHun('/baobiao/jilu?ye=' + dangQianYeGlobal + '&da_xiao=10')
    .then(function (r) {
    var html = '<h3 style="margin:12px 0 8px">最近导出记录</h3>';
    html += '<table class="biao"><thead><tr><th>报表类型</th>' +
      '<th>导出时间</th><th>统计区间</th><th>文件名</th>' +
      '<th>状态</th></tr></thead><tbody>';
    if (!r.lie_biao.length) {
      html += '<tr><td colspan="5" class="kongxu">还没有导出记录，先导出一份 CSV</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      html += '<tr><td>' + x.baobiao_lei_xing + '</td>' +
        '<td>' + (x.dao_chu_shijian || '-') + '</td>' +
        '<td>' + (x.shui_jian_fan_wei || '-') + '</td>' +
        '<td>' + x.wen_jian_ming + '</td>' +
        '<td>' + x.zhuang_tai + '</td></tr>';
    });
    html += '</tbody></table>' +
      fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
    document.getElementById('bb-jilu').innerHTML = html;
  });
};

function daochu_baobiao() {
  var leiXing = document.getElementById('bb-leixing').value;
  var kaishi = document.getElementById('bb-kaishi').value;
  var jieshu = document.getElementById('bb-jieshu').value;
  if (!kaishi || !jieshu) {
    showToast('请先选导出的起止日期', 'cuowu');
    return;
  }
  // 直接触发浏览器下载，CSV 不是 JSON，不能用 jiaoHun 解析
  var url = '/baobiao/daochu?baobiao_lei_xing=' + leiXing +
    '&kaishi=' + kaishi + '&jieshu=' + jieshu;
  var a = document.createElement('a');
  a.href = url;
  a.download = '';
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  showToast('导出完成，浏览器会下载 CSV 文件');
  // 下载完成后刷新导出记录
  setTimeout(function () {
    chongxinJiaZai_baobiao();
  }, 600);
}

window.page_baobiao = daoBaobiaoYe;
window.reload_baobiao = function () { chongxinJiaZai_baobiao(); };
