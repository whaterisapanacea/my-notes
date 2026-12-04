/* 双向对账：对账单、长短款、漏单、自动对账 */

window.chongxinJiaZai_duizhang = function () {
  var canshu = 'duizhang_ri_qi=' +
    document.getElementById('dz-riqi').value +
    '&zhuang_tai=' + document.getElementById('dz-zhuangtai').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/duizhang/list?' + canshu).then(function (r) {
    var lieBiao = ['对账单号', '对账日期', '校区', '长款合计', '短款合计',
      '漏单数', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="7" class="kongxu">还没有对账单，先做一次自动对账</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr id="tr_' + x.id + '">' +
        '<td>' + x.duizhang_hao + '</td><td>' + x.duizhang_ri_qi +
        '</td><td>' + (x.xiaoqu_ming || '全部校区') + '</td>' +
        '<td>' + x.chang_kuan_hui_jia + '</td>' +
        '<td>' + x.duan_kuan_hui_jia + '</td>' +
        '<td>' + x.lou_dan_shu + '</td>' +
        '<td>' + x.zhuang_tai + '</td>' +
        '<td><button class="anniu haibg" onclick="kaixiu_xiangqing_duizhang(' +
        x.id + ')">明细</button></td></tr>';
    });
    document.getElementById('dz-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '<th>操作</th></tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function kaixiu_xiangqing_duizhang(id) {
  jiaoHun('/duizhang/changduankuan_list?duizhang_id=' + id +
    '&ye=1&da_xiao=100').then(function (r) {
    var html = '<h3 style="margin:12px 0 8px">长短款明细</h3>';
    html += '<table class="biao"><thead><tr><th>类型</th><th>金额</th>' +
      '<th>订单ID</th><th>说明</th></tr></thead><tbody>';
    if (!r.lie_biao.length) {
      html += '<tr><td colspan="4" class="kongxu">没有长短款记录</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      html += '<tr><td>' + x.lei_xing + '</td><td>' + x.jin_e +
        '</td><td>' + x.dingdan_id + '</td><td>' + x.shuo_ming +
        '</td></tr>';
    });
    html += '</tbody></table>';
    jiaoHun('/duizhang/oudan_list?duizhang_id=' + id +
      '&ye=1&da_xiao=100').then(function (r2) {
      html += '<h3 style="margin:12px 0 8px">漏单明细</h3>';
      html += '<table class="biao"><thead><tr><th>订单ID</th><th>金额</th>' +
        '<th>说明</th></tr></thead><tbody>';
      if (!r2.lie_biao.length) {
        html += '<tr><td colspan="3" class="kongxu">没有漏单</td></tr>';
      }
      r2.lie_biao.forEach(function (x) {
        html += '<tr><td>' + x.dingdan_id + '</td><td>' + x.jin_e +
          '</td><td>' + x.shuo_ming + '</td></tr>';
      });
      html += '</tbody></table>';
      kaixiangqing('对账单 ' + id + ' 明细', html);
    });
  });
}

function kaixiu_zidong_duizhang() {
  var kaishi = document.getElementById('dz-kaishi').value;
  var jieshu = document.getElementById('dz-jieshu').value;
  if (!kaishi || !jieshu) {
    showToast('请先选对账的起止日期', 'cuowu');
    return;
  }
  jiaoHun('/duizhang/paiban?kaishi=' + kaishi + '&jieshu=' + jieshu)
    .then(function (r) {
    if (!r.ok) {
      showToast(r.msg, 'cuowu');
      return;
    }
    var html = '<div class="huizong-gedan">' +
      '<div class="gedan"><div class="bizi">' + r.he_zhang +
      '</div><div class="mingcheng">平账订单数</div></div>' +
      '<div class="gedan caibg"><div class="bizi">' +
      r.chang_kuan.length + '</div><div class="mingcheng">长款笔数</div>' +
      '</div><div class="gedan caibg"><div class="bizi">' +
      r.duan_kuan.length + '</div><div class="mingcheng">短款笔数</div>' +
      '</div><div class="gedan caibg"><div class="bizi">' +
      r.lou_dan.length + '</div><div class="mingcheng">漏单笔数</div>' +
      '</div></div>';
    if (r.chang_kuan.length) {
      html += '<h3 style="margin:12px 0 8px">长款</h3>' +
        '<table class="biao"><thead><tr><th>金额</th><th>订单ID</th>' +
        '<th>说明</th></tr></thead><tbody>';
      r.chang_kuan.forEach(function (x) {
        html += '<tr><td>' + x.jin_e + '</td><td>' + x.dingdan_id +
          '</td><td>' + x.shuo_ming + '</td></tr>';
      });
      html += '</tbody></table>';
    }
    if (r.duan_kuan.length) {
      html += '<h3 style="margin:12px 0 8px">短款</h3>' +
        '<table class="biao"><thead><tr><th>金额</th><th>订单ID</th>' +
        '<th>说明</th></tr></thead><tbody>';
      r.duan_kuan.forEach(function (x) {
        html += '<tr><td>' + x.jin_e + '</td><td>' + x.dingdan_id +
          '</td><td>' + x.shuo_ming + '</td></tr>';
      });
      html += '</tbody></table>';
    }
    if (r.lou_dan.length) {
      html += '<h3 style="margin:12px 0 8px">漏单</h3>' +
        '<table class="biao"><thead><tr><th>订单ID</th><th>金额</th>' +
        '<th>说明</th></tr></thead><tbody>';
      r.lou_dan.forEach(function (x) {
        html += '<tr><td>' + x.dingdan_id + '</td><td>' + x.jin_e +
          '</td><td>' + x.shuo_ming + '</td></tr>';
      });
      html += '</tbody></table>';
    }
    kaixiangqing('自动对账结果（' + kaishi + ' 至 ' + jieshu + '）', html);
  });
}

function shuru_duizhang() {
  var riQi = document.getElementById('dz-shuru-riqi').value;
  var kaishi = document.getElementById('dz-kaishi').value;
  var jieshu = document.getElementById('dz-jieshu').value;
  if (!riQi) {
    showToast('对账日期不能为空', 'cuowu');
    return;
  }
  jiaoHun('/duizhang/save?duizhang_ri_qi=' + riQi +
    '&kaishi=' + kaishi + '&jieshu=' + jieshu).then(function (r) {
    if (r.ok !== false) {
      showToast(r.msg);
      chongxinJiaZai_duizhang();
    } else {
      showToast(r.msg, 'cuowu');
    }
  });
}

function daoDuizhangYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="date" id="dz-riqi" value="2026-04-16">';
  html += '<select id="dz-zhuangtai"><option value="">全部状态</option>' +
    '<option value="待处理">待处理</option><option value="已处理">已处理</option>' +
    '</select>';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_duizhang()">查询</button>';
  html += '</div>';
  html += '<div class="chaxun">';
  html += '<span>自动对账区间：</span>';
  html += '<input type="date" id="dz-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="dz-jieshu" value="2026-04-30">';
  html += '<button class="anniu caiorange" onclick="kaixiu_zidong_duizhang()">自动对账</button>';
  html += '<input type="date" id="dz-shuru-riqi" value="2026-04-16" placeholder="入账日期">';
  html += '<button class="anniu tijiao" onclick="shuru_duizhang()">生成对账单</button>';
  html += '</div>';
  html += '<div id="dz-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_duizhang();
}

window.page_duizhang = window['daoduizhang.ToUpper()uizhangYe'] || null;

window.page_duizhang = daoDuizhangYe;
window.reload_duizhang = chongxinJiaZai_duizhang;
