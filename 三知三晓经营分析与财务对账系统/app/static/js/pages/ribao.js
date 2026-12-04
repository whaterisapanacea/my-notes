/* 经营日报与定时推送配置 */

function daoRibaoTab(tab) {
  window._dangQianRibaoTab = tab;
  // tab: ribao | peizhi
  var html = '';
  html += '<div class="chaxun">';
  html += '<button class="anniu' + (tab === 'ribao' ? ' tijiao' : ' haibg') +
    '" onclick="daoRibaoTab(\'ribao\')">经营日报</button> ';
  html += '<button class="anniu' + (tab === 'peizhi' ? ' tijiao' : ' haibg') +
    '" onclick="daoRibaoTab(\'peizhi\')">推送配置</button>';
  html += '</div>';
  if (tab === 'ribao') {
    html += '<div class="chaxun">';
    html += '<input type="date" id="rb-riqi" value="2026-04-12">';
    html += '<select id="rb-xiaoqu"><option value="0">全部校区</option></select>';
    html += '<select id="rb-zhuangtai"><option value="">全部状态</option>' +
      '<option value="已推送">已推送</option><option value="未推送">未推送</option>' +
      '</select>';
    html += '<button class="anniu tijiao" onclick="chongxinJiaZai_ribao()">查询</button>';
    html += '<button class="anniu caigreen" onclick="kaixiu_shengcheng_ribao()">生成日报</button>';
    html += '</div>';
    html += '<div id="rb-biao"></div>';
  } else {
    html += '<div class="chaxun">';
    html += '<button class="anniu caigreen" onclick="kaixiu_tianjia_peizhi()">新增推送配置</button>';
    html += '</div>';
    html += '<div id="rb-biao"></div>';
  }
  document.getElementById('content').innerHTML = html;
  if (tab === 'ribao') {
    jiaoHun('/xiaoqu/list?ye=1&da_xiao=100').then(function (r) {
      var sel = document.getElementById('rb-xiaoqu');
      r.lie_biao.forEach(function (x) {
        sel.innerHTML += '<option value="' + x.id + '">' +
          x.ming_cheng + '</option>';
      });
    });
    chongxinJiaZai_ribao();
  } else {
    chongxinJiaZai_peizhi();
  }
}

window.chongxinJiaZai_ribao = function () {
  var canshu = 'ribao_ri_qi=' + document.getElementById('rb-riqi').value +
    '&xiaoqu_id=' + document.getElementById('rb-xiaoqu').value +
    '&zhuang_tai=' + document.getElementById('rb-zhuangtai').value +
    '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/ribao/list?' + canshu).then(function (r) {
    var lieBiao = ['日报ID', '日期', '校区', '营收', '课消', '预警数', '推送时间', '状态'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="8" class="kongxu">还没有日报，点上面的「生成日报」</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr><td>' + x.id + '</td><td>' + x.ribao_ri_qi +
        '</td><td>' + (x.xiaoqu_ming || '全部校区') + '</td>' +
        '<td>' + x.ying_shou + '</td><td>' + x.ke_xiao + '</td>' +
        '<td>' + x.yu_jing_shu + '</td><td>' + (x.tui_song_shijian || '-') +
        '</td><td>' + x.zhuang_tai + '</td></tr>';
    });
    document.getElementById('rb-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

window.chongxinJiaZai_peizhi = function () {
  jiaoHun('/ribao/peizhi_list').then(function (r) {
    var lieBiao = ['配置ID', '推送时间', '接收人', '启用'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="5" class="kongxu">还没有推送配置</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr id="tr_' + x.id + '">' +
        '<td>' + x.id + '</td><td>' + x.tui_song_shijian + '</td>' +
        '<td>' + x.jie_shou_ren + '</td><td>' +
        (x.qiyong ? '启用' : '停用') + '</td>' +
        '<td><button class="anniu haibg" onclick="kaixiu_genggai_peizhi(' +
        x.id + ')">编辑</button> ' +
        '<button class="anniu quxiao" onclick="shanchu_peizhi(' +
        x.id + ')">删除</button></td></tr>';
    });
    document.getElementById('rb-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '<th>操作</th></tr></thead><tbody>' + body +
      '</tbody></table>';
  });
};

function kaixiu_shengcheng_ribao() {
  var riQi = document.getElementById('rb-riqi').value;
  var xiaoquId = document.getElementById('rb-xiaoqu').value;
  if (!riQi) {
    showToast('日报日期不能为空', 'cuowu');
    return;
  }
  jiaoHun('/ribao/shengcheng?ribao_ri_qi=' + riQi +
    '&xiaoqu_id=' + xiaoquId).then(function (r) {
    if (r.ok !== false) {
      showToast('日报已生成：营收 ' + r.ying_shou + '，课消 ' +
        r.ke_xiao + '，预警 ' + r.yu_jing_shu + ' 条');
      chongxinJiaZai_ribao();
    } else {
      showToast(r.msg, 'cuowu');
    }
  });
}

function kaixiu_tianjia_peizhi() {
  kaixianMotaichuang('新增推送配置', [
    {name: 'tui_song_shijian', label: '推送时间（如 09:00）', xuyao: true},
    {name: 'jie_shou_ren', label: '接收人', xuyao: true},
    {name: 'qiyong', label: '启用', type: 'select',
     options: [{value: 1, label: '启用'}, {value: 0, label: '停用'}]},
  ], '/ribao/peizhi_add');
}

function kaixiu_genggai_peizhi(id) {
  jiaoHun('/ribao/peizhi_list').then(function (r) {
    var x = null;
    r.lie_biao.forEach(function (t) {
      if (t.id === id) x = t;
    });
    if (!x) return;
    kaixianMotaichuang('编辑推送配置', [
      {name: 'tui_song_shijian', label: '推送时间', value: x.tui_song_shijian,
       xuyao: true},
      {name: 'jie_shou_ren', label: '接收人', value: x.jie_shou_ren,
       xuyao: true},
      {name: 'qiyong', label: '启用', type: 'select', value: x.qiyong,
       options: [{value: 1, label: '启用'}, {value: 0, label: '停用'}]},
    ], '/ribao/peizhi_update?id=' + id);
  });
}

function shanchu_peizhi(id) {
  querenShanchu('确定删除这条推送配置吗？',
    '/ribao/peizhi_delete?id=' + id);
}

window.page_ribao = function () {
  daoRibaoTab('ribao');
};
window.reload_ribao = function () {
  var tab = window._dangQianRibaoTab || 'ribao';
  if (tab === 'ribao') chongxinJiaZai_ribao();
  else chongxinJiaZai_peizhi();
};
