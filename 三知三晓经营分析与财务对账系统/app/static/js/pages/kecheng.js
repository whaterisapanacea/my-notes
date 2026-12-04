/* 课程管理 */

window.chongxinJiaZai_kecheng = function () {
  var mingCheng = document.getElementById('kc-mingcheng').value.trim();
  var leiBie = document.getElementById('kc-leibie').value;
  var canshu = 'ming_cheng=' + encodeURIComponent(mingCheng) +
    '&lei_bie=' + leiBie + '&ye=' + dangQianYeGlobal + '&da_xiao=10';
  jiaoHun('/kecheng/list?' + canshu).then(function (r) {
    var lieBiao = ['ID', '课程名称', '类别', '单价', '总课时', '适用校区'];
    var head = lieBiao.map(function (l) { return '<th>' + l + '</th>'; })
      .join('');
    var body = '';
    if (!r.lie_biao.length) {
      body = '<tr><td colspan="7" class="kongxu">还没有课程，先添加一个</td></tr>';
    }
    r.lie_biao.forEach(function (x) {
      body += '<tr id="tr_' + x.id + '">' +
        '<td>' + x.id + '</td><td>' + x.ming_cheng + '</td>' +
        '<td>' + (x.lei_bie || '-') + '</td><td>' + x.dan_jia +
        '</td><td>' + x.zong_ke_shi + '</td>' +
        '<td>' + (x.shi_yong_xiaoqu || '-') + '</td>' +
        '<td><button class="anniu haibg" onclick="kaixiu_genggai_kecheng(' +
        x.id + ')">编辑</button> ' +
        '<button class="anniu quxiao" onclick="shanchu_kecheng(' +
        x.id + ',\'' + x.ming_cheng + '\')">删除</button></td></tr>';
    });
    document.getElementById('kc-biao').innerHTML =
      '<table class="biao"><thead><tr>' + head +
      '<th>操作</th></tr></thead><tbody>' + body +
      '</tbody></table>' + fenyeHtml(1, dangQianYeGlobal, r.zong, r.da_xiao);
  });
};

function kaixiu_tianjia_kecheng() {
  kaixianMotaichuang('新增课程', [
    {name: 'ming_cheng', label: '课程名称', xuyao: true},
    {name: 'lei_bie', label: '类别'},
    {name: 'dan_jia', label: '单价', type: 'number', xuyao: true},
    {name: 'zong_ke_shi', label: '总课时', type: 'number', xuyao: true},
    {name: 'shi_yong_xiaoqu', label: '适用校区'},
  ], '/kecheng/add');
}

function kaixiu_genggai_kecheng(id) {
  jiaoHun('/kecheng/list?ye=1&da_xiao=100').then(function (r) {
    var x = null;
    r.lie_biao.forEach(function (t) {
      if (t.id === id) x = t;
    });
    if (!x) return;
    kaixianMotaichuang('编辑课程', [
      {name: 'ming_cheng', label: '课程名称', value: x.ming_cheng,
       xuyao: true},
      {name: 'lei_bie', label: '类别', value: x.lei_bie},
      {name: 'dan_jia', label: '单价', value: x.dan_jia, type: 'number',
       xuyao: true},
      {name: 'zong_ke_shi', label: '总课时', value: x.zong_ke_shi,
       type: 'number', xuyao: true},
      {name: 'shi_yong_xiaoqu', label: '适用校区', value: x.shi_yong_xiaoqu},
    ], '/kecheng/update?id=' + id);
  });
}

function shanchu_kecheng(id, mingCheng) {
  querenShanchu('确定删除课程「' + mingCheng + '」吗？有关联订单的课程不能删除。',
    '/kecheng/shan_chu?id=' + id);
}

function daoKechengYe() {
  var html = '';
  html += '<div class="chaxun">';
  html += '<input type="text" id="kc-mingcheng" placeholder="课程名称">';
  html += '<select id="kc-leibie"><option value="">全部类别</option>' +
    '<option value="英语">英语</option><option value="数学">数学</option>' +
    '<option value="语文">语文</option><option value="编程">编程</option>' +
    '<option value="美术">美术</option></select>';
  html += '<button class="anniu tijiao" onclick="chongxinJiaZai_kecheng()">查询</button>';
  html += '<button class="anniu caigreen" onclick="kaixiu_tianjia_kecheng()">新增课程</button>';
  html += '</div>';
  html += '<div id="kc-biao"></div>';
  document.getElementById('content').innerHTML = html;
  chongxinJiaZai_kecheng();
}

window.page_kecheng = window['daokecheng.ToUpper()echengYe'] || null;

window.page_kecheng = daoKechengYe;
window.reload_kecheng = chongxinJiaZai_kecheng;
