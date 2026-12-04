/* 经营看板：六类指标，支持按时间/校区/课程/渠道下钻 */

window.chongxinJiaZai_kanban = function () {
  var leiXing = document.getElementById('kb-leixing').value;
  var kaishi = document.getElementById('kb-kaishi').value;
  var jieshu = document.getElementById('kb-jieshu').value;
  var xiaoquId = document.getElementById('kb-xiaoqu').value;
  var kechengId = document.getElementById('kb-kecheng').value;
  var qudaoId = document.getElementById('kb-qudao').value;
  var canshu = 'zhi_biao_lei_xing=' + leiXing +
    '&kaishi=' + kaishi + '&jieshu=' + jieshu +
    '&xiaoqu_id=' + xiaoquId + '&kecheng_id=' + kechengId +
    '&qudao_id=' + qudaoId + '&ye=' + dangQianYeGlobal +
    '&da_xiao=10';
  jiaoHun('/kanban/list?' + canshu).then(function (r) {
    var box = document.getElementById('kb-biao');
    var lieBiao = ['日期', '校区', '课程', '渠道', '数值', '数量'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="6" class="kongxu">这个条件下还没有数据</td></tr>';
    } else {
      r.lie_biao.forEach(function (x) {
        body += '<tr><td>' + x.zhou_qi + '</td><td>' +
          (x.xiaoqu_ming || '-') + '</td><td>' +
          (x.kecheng_ming || '-') + '</td><td>' +
          (x.qudao_ming || '-') + '</td><td>' + x.zhi_zhi +
          '</td><td>' + x.shu_liang + '</td></tr>';
      });
    }
    box.innerHTML = '<table class="biao"><thead><tr>' + head +
      '</tr></thead><tbody>' + body + '</tbody></table>' +
      fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
  jiaoHun('/kanban/huizong?' + canshu).then(function (r) {
    var g = document.getElementById('kb-huizong');
    var html = '<div class="huizong-gedan">' +
      '<div class="gedan"><div class="bizi">' + r.zhi_zhi_sum +
      '</div><div class="mingcheng">合计</div></div>' +
      '<div class="gedan"><div class="bizi">' + r.shu_liang_sum +
      '</div><div class="mingcheng">数量合计</div></div>' +
      '<div class="gedan"><div class="bizi">' + r.tiao_shu +
      '</div><div class="mingcheng">记录数</div></div></div>';
    // 三个下钻维度
    html += '<div class="chaxun" style="margin-top:4px">';
    if (r.by_xiaoqu && r.by_xiaoqu.length) {
      html += '<button class="anniu haibg" onclick="qiehuanYe(\'xiaoqu\',1)">按校区下钻</button>';
    }
    if (r.by_qudao && r.by_qudao.length) {
      html += '<button class="anniu haibg" onclick="qiehuanYe(\'qudao\',3)">按渠道下钻</button>';
    }
    if (r.by_kecheng && r.by_kecheng.length) {
      html += '<button class="anniu haibg" onclick="qiehuanYe(\'kecheng\',2)">按课程下钻</button>';
    }
    html += '</div>';
    g.innerHTML = html;
  });
};

function daoKanbanYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<select id="kb-leixing">';
  [['ying_shou', '营收'], ['ke_xiao', '课消'], ['dao_fang', '到访'],
   ['zhuan_hua', '转化'], ['xu_fei', '续费'], ['tui_fei', '退费']
  ].forEach(function (x) {
    html += '<option value="' + x[0] + '">' + x[1] + '</option>';
  });
  html += '</select>';
  html += '<input type="date" id="kb-kaishi" value="2026-03-01">';
  html += '<span>至</span>';
  html += '<input type="date" id="kb-jieshu" value="2026-04-30">';
  html += '<select id="kb-xiaoqu"><option value="0">全部校区</option></select>';
  html += '<select id="kb-kecheng"><option value="0">全部课程</option></select>';
  html += '<select id="kb-qudao"><option value="0">全部渠道</option></select>';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_kanban()">查询</button>';
  html += '<button class="anniu haibg" onclick="jianduan_kanban()">看汇总</button>';
  html += '</div>';
  html += '<div id="kb-huizong"></div>';
  html += '<div id="kb-biao"></div>';
  document.getElementById('content').innerHTML = html;
  jiaoHun('/xiaoqu/list?ye=1&da_xiao=100').then(function (r) {
    var sel = document.getElementById('kb-xiaoqu');
    r.lie_biao.forEach(function (x) {
      sel.innerHTML += '<option value="' + x.id + '">' +
        x.ming_cheng + '</option>';
    });
  });
  jiaoHun('/kecheng/list?ye=1&da_xiao=100').then(function (r) {
    var sel = document.getElementById('kb-kecheng');
    r.lie_biao.forEach(function (x) {
      sel.innerHTML += '<option value="' + x.id + '">' +
        x.ming_cheng + '</option>';
    });
  });
  jiaoHun('/qudao/list?ye=1&da_xiao=100').then(function (r) {
    var sel = document.getElementById('kb-qudao');
    r.lie_biao.forEach(function (x) {
      sel.innerHTML += '<option value="' + x.id + '">' +
        x.ming_cheng + '</option>';
    });
  });
  chongxinJiaZai_kanban();
}

function jianduan_kanban() {
  // 只显示汇总 Gedan，不显示明细
  chongxinJiaZai_kanban();
}

window.chongxinJiaZai = daoKanbanYe;

window.page_kanban = window['daokanban.ToUpper()anbanYe'] || null;

window.page_kanban = daoKanbanYe;
window.reload_kanban = chongxinJiaZai_kanban;
