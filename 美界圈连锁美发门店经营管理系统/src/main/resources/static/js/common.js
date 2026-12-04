// 几个页面都要用的东西放这

var tiShiYuan = null;

function xianShiTiShi(neiRong, leiXing) {
    var he = document.getElementById('ti-shi');
    if (!he) {
        return;
    }
    he.className = 'ti-shi xian-shi ' + leiXing;
    he.innerHTML = neiRong;
    if (tiShiYuan) {
        clearTimeout(tiShiYuan);
    }
    tiShiYuan = setTimeout(function () {
        he.className = 'ti-shi';
    }, 4000);
}

function xianShiChengGong(xinXi) {
    xianShiTiShi(xinXi, 'cheng-gong');
}

function xianShiShiBai(xinXi) {
    xianShiTiShi(xinXi, 'shi-bai');
}

// 请求失败统一弹提示，免得页面上一片空白
function chuCuTiShi(e) {
    console.error(e);
    xianShiShiBai('连不上服务器，检查一下服务是不是还在跑');
}

async function houTaiQingQiu(luJing, fangFa, canShu) {
    var fangFaZheng = fangFa || 'GET';
    var xuanXiang = { method: fangFaZheng, headers: { 'Content-Type': 'application/json' } };
    var wen = '';
    if (canShu !== undefined && canShu !== null) {
        var canShuWen = new URLSearchParams();
        for (var k in canShu) {
            if (canShu[k] !== undefined && canShu[k] !== null && canShu[k] !== '') {
                canShuWen.append(k, canShu[k]);
            }
        }
        wen = canShuWen.toString();
    }
    if (fangFaZheng === 'GET') {
        xuanXiang.url = wen.length > 0 ? luJing + '?' + wen : luJing;
    } else if (fangFaZheng === 'DELETE') {
        // 删除也是带参数的，参数放 query 里
        xuanXiang.url = wen.length > 0 ? luJing + '?' + wen : luJing;
    } else if (canShu !== undefined && canShu !== null) {
        xuanXiang.url = luJing;
        xuanXiang.body = JSON.stringify(canShu);
    } else {
        xuanXiang.url = luJing;
    }
    var xiangYing = await fetch(xuanXiang.url, xuanXiang);
    return await xiangYing.json();
}

// 后端统一返回 {chengGong, xinXi, ...}，这里拆一下
function jieXiJieGuo(jieGuo, chengGongHou) {
    if (jieGuo && jieGuo.chengGong === false) {
        xianShiShiBai(jieGuo.xinXi || '操作没成功');
        // 弹窗开着的时候，页面顶上那条看不见，顺便在弹窗里也说一遍
        var kaiZhe = document.querySelectorAll('.mo-tai-meng-liao.xiang-shang');
        for (var i = 0; i < kaiZhe.length; i++) {
            var nei = kaiZhe[i].querySelector('.mo-tai-nei .ti-shi');
            if (nei) {
                nei.className = 'ti-shi xian-shi shi-bai';
                nei.textContent = jieGuo.xinXi || '操作没成功';
            }
        }
        return false;
    }
    if (chengGongHou) {
        chengGongHou(jieGuo);
    }
    return true;
}

// 表格渲染，空数据显示提示而不是留白
function tianXieBiaoGe(biaoTi, lieShu, shuJu, kuan, meiGe) {
    var tbody = biaoTi.querySelector('tbody');
    if (!tbody) {
        return;
    }
    if (!shuJu || shuJu.length === 0) {
        tbody.innerHTML = '<tr><td colspan="' + lieShu + '">'
            + '<div class="kong-zhuang-tai">'
            + '<span class="biao-shi">这里还没有数据</span>把上面的条件放宽一点再试试</div></td></tr>';
        return;
    }
    var html = '';
    for (var i = 0; i < shuJu.length; i++) {
        var hang = shuJu[i];
        html += '<tr>';
        for (var j = 0; j < meiGe.length; j++) {
            var zi = meiGe[j];
            if (zi.caoZuo) {
                html += '<td class="cao-zuo">' + zi.caoZuo(hang) + '</td>';
            } else {
                var zhi = hang[zi.shu];
                if (zhi === undefined || zhi === null || zhi === '') {
                    zhi = '-';
                }
                if (zi.geShu) {
                    zhi = geShu(zhi);
                }
                if (zi.zhongLei) {
                    html += '<td' + (zi.jingDu ? ' class="' + zi.jingDu + '"' : '') + '>'
                        + zhongLei(zhi) + '</td>';
                } else {
                    html += '<td' + (zi.jingDu ? ' class="' + zi.jingDu + '"' : '') + '>'
                        + zhi + '</td>';
                }
            }
        }
        html += '</tr>';
    }
    tbody.innerHTML = html;
}

// 数字加千分位
function geShu(zhi) {
    var num = Number(zhi);
    if (isNaN(num)) {
        return zhi;
    }
    return num.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

function yuanGe(zhi) {
    var num = Number(zhi);
    if (isNaN(num)) {
        return zhi;
    }
    return num.toFixed(2);
}

// 状态标签，不同状态给不同颜色
function zhongLei(zhi, leiBie) {
    var peiZhi = {
        '在职': 'he', '营业中': 'he', '正常': 'he', '上架': 'he', '已收款': 'he',
        '已确认': 'lan', '已到店': 'lan', '银卡': 'lan', '金卡': 'lan', '黑金': 'lan',
        '待确认': 'huang', '休假': 'huang', '停用': 'huang', '冻结': 'huang',
        '已取消': 'hui', '离职': 'hui', '停业': 'hui', '下架': 'hui',
        '已退单': 'hong'
    };
    var yanSe = peiZhi[zhi] || 'hui';
    if (leiBie === 'hong') {
        yanSe = 'hong';
    }
    if (leiBie === 'huang') {
        yanSe = 'huang';
    }
    return '<span class="biao-qian ' + yanSe + '">' + zhi + '</span>';
}

// 分页条
function tianXieFenYe(fenYeTi, jieGuo, chuanXing) {
    var yuan = fenYeTi.querySelector('.ye-shu');
    if (!yuan) {
        return;
    }
    var ye = jieGuo.ye || 1;
    var yeShu = jieGuo.yeShu || 0;
    var zongShu = jieGuo.zongShu || 0;
    var html = '<span>共 ' + zongShu + ' 条</span>';
    html += '<button class="anniu" data-ye="' + (ye - 1) + '">上一页</button>';
    var kaiShi = Math.max(1, ye - 2);
    var jieShu = Math.min(yeShu, kaiShi + 4);
    for (var i = kaiShi; i <= jieShu; i++) {
        html += '<button class="anniu' + (i === ye ? ' jin-zhong' : '') + '" data-ye="'
            + i + '">' + i + '</button>';
    }
    html += '<button class="anniu" data-ye="' + (ye + 1) + '">下一页</button>';
    html += '<span>第 ' + ye + ' / ' + (yeShu > 0 ? yeShu : 1) + ' 页</span>';
    yuan.innerHTML = html;
    var anNiu = yuan.querySelectorAll('.anniu');
    for (var k = 0; k < anNiu.length; k++) {
        anNiu[k].onclick = function () {
            var target = Number(this.getAttribute('data-ye'));
            if (target < 1 || target > yeShu) {
                return;
            }
            chuanXing(target);
        };
    }
}

// 打开弹窗
function daKaiMoTai(moTaiId) {
    var moTai = document.getElementById(moTaiId);
    if (moTai) {
        moTai.classList.add('xiang-shang');
    }
}

function guanBiMoTai(moTaiId) {
    var moTai = document.getElementById(moTaiId);
    if (moTai) {
        moTai.classList.remove('xiang-shang');
    }
}

// 点弹窗外面关掉
function sheZhiMoTaiGuanBi(moTaiId) {
    var moTai = document.getElementById(moTaiId);
    if (!moTai) {
        return;
    }
    moTai.addEventListener('click', function (e) {
        if (e.target === moTai) {
            guanBiMoTai(moTaiId);
        }
    });
}

// 取下拉框的值
function huoQuXiaLa(id) {
    var el = document.getElementById(id);
    if (!el) {
        return '';
    }
    return el.value;
}

// 表单里所有 input/select 打包成对象
function huoQuBiaoDan(moTaiId) {
    var moTai = document.getElementById(moTaiId);
    var shuJu = {};
    var yuanSu = moTai.querySelectorAll('input, select, textarea');
    for (var i = 0; i < yuanSu.length; i++) {
        var e = yuanSu[i];
        if (!e.name) {
            continue;
        }
        if (e.type === 'checkbox') {
            shuJu[e.name] = e.checked;
        } else if (e.type === 'number') {
            shuJu[e.name] = e.value === '' ? null : Number(e.value);
        } else {
            shuJu[e.name] = e.value;
        }
    }
    return shuJu;
}

// 填表单
function tianBiaoDan(moTaiId, shuJu) {
    var moTai = document.getElementById(moTaiId);
    for (var k in shuJu) {
        var e = moTai.querySelector('[name="' + k + '"]');
        if (e) {
            e.value = shuJu[k] === null || shuJu[k] === undefined ? '' : shuJu[k];
        }
    }
}

// 清空表单，下拉框回到第一项，不能真清成空
function qingKongBiaoDan(moTaiId, baoLiuId) {
    var moTai = document.getElementById(moTaiId);
    var yuanSu = moTai.querySelectorAll('input, select, textarea');
    for (var i = 0; i < yuanSu.length; i++) {
        var e = yuanSu[i];
        if (e.name && e.name === baoLiuId) {
            continue;
        }
        if (e.tagName === 'SELECT') {
            e.selectedIndex = 0;
        } else if (e.type === 'checkbox') {
            e.checked = false;
        } else {
            e.value = '';
        }
    }
}

// 加载门店下拉框，好多页面都要用
async function tianXieMenDianXiaLa(xuanZeId, baoLiuKong, queRenZhuangTai) {
    var xuanZe = document.getElementById(xuanZeId);
    if (!xuanZe) {
        return;
    }
    var menDian = await houTaiQingQiu('/mendian/list', 'GET');
    var html = '<option value="">' + (baoLiuKong || '全部门店') + '</option>';
    for (var i = 0; i < menDian.length; i++) {
        if (queRenZhuangTai && menDian[i].zhuangTai !== queRenZhuangTai) {
            continue;
        }
        html += '<option value="' + menDian[i].id + '">' + menDian[i].menDianMing
            + '</option>';
    }
    xuanZe.innerHTML = html;
}

// 发型师下拉
async function tianXieFaXingShiXiaLa(xuanZeId, baoLiuKong, menDianId) {
    var xuanZe = document.getElementById(xuanZeId);
    if (!xuanZe) {
        return;
    }
    var renYuan = await houTaiQingQiu('/faxingshi/all', 'GET', { menDianId: menDianId });
    var html = '<option value="">' + (baoLiuKong || '全部发型师') + '</option>';
    for (var i = 0; i < renYuan.length; i++) {
        html += '<option value="' + renYuan[i].id + '">' + renYuan[i].xingMing
            + '（' + renYuan[i].zhiJi + '）</option>';
    }
    xuanZe.innerHTML = html;
}

// 确认删除
function queRenShanChu(huiYuan, houZhi) {
    if (confirm('确定要' + huiYuan + '吗？这个操作撤不回来')) {
        houZhi();
    }
}

// 弹窗里的提示条，弹窗打开时页面顶上的那条看不见，得多说一遍
function xianShiMoTaiTiShi(moTaiId, neiRong, leiXing) {
    var he = document.getElementById(moTaiId + '-ti-shi');
    if (!he) {
        var moTai = document.getElementById(moTaiId);
        if (!moTai) {
            return;
        }
        var nei = moTai.querySelector('.mo-tai-nei');
        if (!nei) {
            return;
        }
        he = document.createElement('div');
        he.className = 'ti-shi';
        he.id = moTaiId + '-ti-shi';
        nei.insertBefore(he, nei.firstChild);
    }
    he.className = 'ti-shi xian-shi ' + leiXing;
    he.textContent = neiRong;
}

// 弹窗打开时把旧的提示清掉
function moTaiNeiXianShiTiShi(moTaiId) {
    var he = document.getElementById(moTaiId + '-ti-shi');
    if (he) {
        he.className = 'ti-shi';
        he.textContent = '';
    }
}

// 日期时间本地值转后端要的格式
function benDiShiJian(zhi) {
    if (!zhi) {
        return null;
    }
    return zhi.replace('T', ' ');
}

// 今天的日期
function jinTian() {
    var d = new Date();
    var m = d.getMonth() + 1;
    var r = d.getDate();
    return d.getFullYear() + '-' + (m < 10 ? '0' + m : m) + '-' + (r < 10 ? '0' + r : r);
}

// 今天往前推多少天
function tuiTian(shu) {
    var d = new Date();
    d.setDate(d.getDate() - shu);
    var m = d.getMonth() + 1;
    var r = d.getDate();
    return d.getFullYear() + '-' + (m < 10 ? '0' + m : m) + '-' + (r < 10 ? '0' + r : r);
}
