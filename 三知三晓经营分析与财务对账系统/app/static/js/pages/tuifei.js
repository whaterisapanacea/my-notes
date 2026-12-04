/* 退费申请、审批与退款进度追踪 */

function daoTuifeiTab(tab) {
  window._dangQianTuifeiTab = tab;
  // tab: shenqing | shenpi | jindu
  var html = '';
  html += '<div class="chaxun">';
  html += '<button class="anniu' + (tab === 'shenqing' ? ' tijiao' : ' haibg') +
    '" onclick="daoTuifeiTab(\'shenqing\')">退费申请</button> ';
  html += '<button class="anniu' + (tab === 'shenpi' ? ' tijiao' : ' haibg') +
    '" onclick="daoTuifeiTab(\'shenpi\')">审批记录</button> ';
  html += '<button class="anniu' + (tab === 'jindu' ? ' tijiao' : ' haibg') +
    '" onclick="daoTuifeiTab(\'jindu\')">退款进度</button>';
  html += '</div>';
  if (tab === 'shenqing') {
    html += '<div class="chaxun">';
    html += '<input type="text" id="tf-haohao" placeholder="订单号">';
    html += '<select id="tf-xiaoqu"><option value="0">全部校区</option></select>';
    html += '<select id="tf-zhuangtai"><option value="">全部状态</option>' +
      '<option value="待审批">待审批</option><option value="已批准">已批准</option>' +
      '<option value="已驳回">已驳回</option></select>';
    html += '<button class="anniu tijiao" onclick="chongxinJiaZai_tfshenqing()">查询</button>';
    html += '<button class="anniu caigreen" onclick="kaixiu_tianjia_shenqing()">新增退费申请</button>';
    html += '</div>';
    html += '<div id="tf-biao"></div>';
  } else if (tab === 'shenpi') {
    html += '<div id="tf-biao"></div>';
  } else {
    html += '<div class="chaxun">';
    html += '<select id="tf-jindu-shenqing"><option value="0">全部申请</option></select>';
    html += '<select id="tf-jindu-zhuangtai"><option value="">全部状态</option>' +
      '<option value="进行中">进行中</option><option value="已完成">已完成</option></select>';
    html += '<button class="anniu tijiao" onclick="chongxinJiaZai_tfjindu()">查询</button>';
    html += '</div>';
    html += '<div id="tf-biao"></div>';
  }
  document.getElementById('content').innerHTML = html;
  if (tab === 'shenqing') {
    jiaoHun('/xiaoqu/list?ye=1&da_xiao=100').then(function (r) {
      var sel = document.getElementById('tf-xiaoqu');
      r.lie_biao.forEach(function (x) {
        sel.innerHTML += '<option value="' + x.id + '">' +
          x.ming_cheng + '</option>';
      });
    });
    chongxinJiaZai_tfshenqing();
  } else if (tab === 'shenpi') {
    chongxinJiaZai_tfshenpi();
  } else {
    chongxinJiaZai_tfjindu();
  }
}

window.chongxinJiaZai_tfshenqing = function () {
  var canshu = 'dingdan_hao=' +
    encodeURIComponent(document.getElementById('tf-haohao').value.trim()) +
    '&xiaoqu_id=' + document.getElementById('tf-xiaoqu').value +
    '&zhuang_tai=' + document.getElementById('tf-zhuangtai').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/tuifei/shenqing_list?' + canshu).then(function (r) {
    var lieBiao = ['申请号', '订单号', '学员', '校区', '退费金额', '原因',
      '申请人', '申请时间', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="9" class="kongxu">还没有退费申请</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr><td>' + x.shen_qing_hao + '</td><td>' +
        (x.dingdan_hao || '-') + '</td><td>' + (x.xueyuan || '-') +
        '</td><td>' + (x.xiaoqu_ming || '-') + '</td><td>' +
        x.tui_fei_jin_e + '</td><td>' + (x.yu_yin || '-') + '</td>' +
        '<td>' + (x.shen_qing_ren || '-') + '</td><td>' +
        x.shen_qing_shijian + '</td><td>' + x.zhuang_tai + '</td></tr>';
    });
    document.getElementById('tf-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

window.chongxinJiaZai_tfshenpi = function () {
  jiaoHun('/tuifei/shenpi_list?ye=1&da_xiao=10').then(function (r) {
    var lieBiao = ['审批号', '申请ID', '审批人', '审批结果', '意见', '审批时间'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="6" class="kongxu">还没有审批记录</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr><td>' + x.id + '</td><td>' + x.shen_qing_id +
        '</td><td>' + (x.shen_pi_ren || '-') + '</td><td>' +
        x.shen_pi_jie_guo + '</td><td>' + (x.yi_jian || '-') +
        '</td><td>' + x.shen_pi_shijian + '</td></tr>';
    });
    document.getElementById('tf-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

window.chongxinJiaZai_tfjindu = function () {
  var canshu = 'shen_qing_id=' +
    document.getElementById('tf-jindu-shenqing').value +
    '&zhuang_tai=' + document.getElementById('tf-jindu-zhuangtai').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/tuifei/jindu_list?' + canshu).then(function (r) {
    var lieBiao = ['进度号', '申请ID', '节点', '节点时间', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="5" class="kongxu">还没有退款进度记录</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr><td>' + x.id + '</td><td>' + x.shen_qing_id +
        '</td><td>' + x.jie_dian + '</td><td>' + x.jie_dian_shijian +
        '</td><td>' + x.zhuang_tai + '</td></tr>';
    });
    document.getElementById('tf-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function kaixiu_tianjia_shenqing() {
  kaixianMotaichuang('新增退费申请', [
    {name: 'dingdan_id', label: '订单ID', xuyao: true},
    {name: 'xueyuan', label: '学员'},
    {name: 'xiaoqu_id', label: '校区ID'},
    {name: 'tui_fei_jin_e', label: '退费金额', type: 'number', xuyao: true},
    {name: 'yu_yin', label: '退费原因', xuyao: true},
    {name: 'shen_qing_ren', label: '申请人'},
  ], '/tuifei/add');
}

function kaixiu_shenpishou(id) {
  kaixianMotaichuang('审批', [
    {name: 'shen_qing_id', label: '申请ID', value: id, xuyao: true},
    {name: 'shen_pi_ren', label: '审批人', xuyao: true},
    {name: 'shen_pi_jie_guo', label: '审批结果', type: 'select',
     options: [{value: '批准', label: '批准'},
                {value: '驳回', label: '驳回'}]},
    {name: 'yi_jian', label: '审批意见'},
  ], '/tuifei/shenpi');
}

function kaixiu_biaojishenqing(id) {
  // 进度页里把进行中的节点标成已完成
  if (!confirm('把这条申请的进行中节点标成已完成？')) return;
  querenShanchu('标记进度', '/tuifei/wancheng?shen_qing_id=' + id +
    '&jie_dian=原路退款');
}

window.page_tuifei = function () {
  daoTuifeiTab('shenqing');
};
window.reload_tuifei = function () {
  var tab = window._dangQianTuifeiTab || 'shenqing';
  if (tab === 'shenqing') chongxinJiaZai_tfshenqing();
  else if (tab === 'shenpi') chongxinJiaZai_tfshenpi();
  else chongxinJiaZai_tfjindu();
};
