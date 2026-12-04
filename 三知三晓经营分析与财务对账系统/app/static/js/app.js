/* 侧边导航与页面装载 */

var MENUS = [
  {ming_cheng: '经营看板', file: 'kanban'},
  {ming_cheng: '校区管理', file: 'xiaoqu'},
  {ming_cheng: '课程管理', file: 'kecheng'},
  {ming_cheng: '渠道管理', file: 'qudao'},
  {ming_cheng: '支付流水', file: 'zhifu'},
  {ming_cheng: '订单流水', file: 'dingdan'},
  {ming_cheng: '双向对账', file: 'duizhang'},
  {ming_cheng: '差额核对', file: 'chae'},
  {ming_cheng: '退费申请', file: 'tuifei'},
  {ming_cheng: '发票管理', file: 'fapiao'},
  {ming_cheng: '税务信息', file: 'shuiwu'},
  {ming_cheng: '报表导出', file: 'baobiao'},
  {ming_cheng: '异常预警', file: 'yujing'},
  {ming_cheng: '经营日报', file: 'ribao'},
];

function daoCaidan() {
  var nav = document.getElementById('side-nav');
  var html = '';
  MENUS.forEach(function (m, i) {
    html += '<a href="javascript:qiehuanYe(\'' + m.file +
      '\',' + i + ')"' + (i === 0 ? ' class="active"' : '') +
      '>' + m.ming_cheng + '</a>';
  });
  nav.innerHTML = html;
}

function qiehuanYe(file, suoyin) {
  document.getElementById('page-title').textContent =
    MENUS[suoyin].ming_cheng;
  var links = document.querySelectorAll('#side-nav a');
  links.forEach(function (a) { a.classList.remove('active'); });
  if (links[suoyin]) links[suoyin].classList.add('active');
  dangQianYeGlobal = 1;
  // 每页暴露 page_<名>（首次渲染）和 reload_<名>（翻页重查）
  var render = window['page_' + file];
  window.chongxinJiaZai = window['reload_' + file] || function () {};
  if (render) render();
}

document.addEventListener('DOMContentLoaded', function () {
  daoCaidan();
  qiehuanYe('kanban', 0);
});
