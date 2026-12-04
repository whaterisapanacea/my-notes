var dangQianYe = 1;
var xiangMuList = [];
var haoCaiList = [];
var kaiDanXiangMu = [];
var kaiDanHaoCai = [];

async function jiaZaiList(ye) {
    dangQianYe = ye || 1;
    try {
        var jieGuo = await houTaiQingQiu('/kaidan/list', 'GET', {
            guanJianZi: huoQuXiaLa('guan-jian-zi'),
            kaiShi: huoQuXiaLa('kai-shi') ? huoQuXiaLa('kai-shi') + ' 00:00:00' : '',
            jieShu: huoQuXiaLa('jie-shu') ? huoQuXiaLa('jie-shu') + ' 23:59:59' : '',
            menDianId: huoQuXiaLa('men-dian'),
            faXingShiId: huoQuXiaLa('fa-xing-shi'),
            zhiFuFangShi: huoQuXiaLa('zhi-fu-fang-shi'),
            zhuangTai: huoQuXiaLa('zhuang-tai'),
            ye: dangQianYe,
            daXiao: 10
        });
        var meiGe = [
            { shu: 'gongDanHao' },
            { shu: 'guKeXingMing' },
            { shu: 'menDianMing' },
            { shu: 'faXingShiXingMing' },
            { shu: 'yuanJiaHeJi', geShu: true, jingDu: 'shu-zi' },
            { shu: 'zheKou', jingDu: 'shu-zi' },
            { shu: 'yingShou', geShu: true, jingDu: 'shu-zi' },
            { shu: 'shiShou', geShu: true, jingDu: 'shu-zi' },
            { shu: 'zhiFuFangShi' },
            { shu: 'zhuangTai', zhongLei: true },
            {
                caoZuo: function (hang) {
                    var btn = '<button class="anniu lan" onclick="kanXiangQing(' + hang.id
                        + ')">明细</button>';
                    if (hang.zhuangTai === '已收款') {
                        btn = btn + '<button class="anniu" onclick="tuiDan(' + hang.id
                            + ')">退单</button>';
                    }
                    return btn;
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#kai-dan-biao').closest('table'),
            11, jieGuo.rows, null, meiGe);
        tianXieFenYe(document.querySelector('.fen-ye'), jieGuo, jiaZaiList);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kaiShouYinTai() {
    kaiDanXiangMu = [];
    kaiDanHaoCai = [];
    document.getElementById('kd-yuan-jia').textContent = '0.00';
    document.getElementById('kd-ying-shou').textContent = '0.00';
    document.getElementById('kd-shi-shou').value = '';
    document.getElementById('kd-bei-zhu').value = '';
    document.getElementById('kd-zhe-kou').value = '1';
    document.getElementById('kd-gu-ke').value = '';
    document.getElementById('kd-hui-yuan').value = '';
    document.getElementById('kd-zhi-fu').value = '现金';
    tianXieXiangMuLie();
    tianXieHaoCaiLie();
    moTaiNeiXianShiTiShi('kai-dan-mo-tai');
    daKaiMoTai('kai-dan-mo-tai');
}

async function tianXieXiangMuLie() {
    var rongQi = document.getElementById('kd-xiang-mu-lie');
    if (xiangMuList.length === 0) {
        xiangMuList = await houTaiQingQiu('/xiangmu/shangjia', 'GET');
    }
    var html = '';
    for (var i = 0; i < kaiDanXiangMu.length; i++) {
        var hang = kaiDanXiangMu[i];
        html += '<div class="hang">';
        html += '<select class="xm-sel" data-idx="' + i + '">';
        for (var j = 0; j < xiangMuList.length; j++) {
            var xm = xiangMuList[j];
            var xuanZhong = hang.xiangMuId === xm.id ? ' selected' : '';
            html += '<option value="' + xm.id + '"' + xuanZhong + '>' + xm.xiangMuMing
                + '（' + xm.biaoZhunJia + '元）</option>';
        }
        html += '</select>';
        html += '<input type="number" class="dj-in" data-idx="' + i + '" step="0.01" min="0"'
            + ' value="' + (hang.danJia === null ? '' : hang.danJia) + '" placeholder="单价">';
        html += '<input type="number" class="sl-in" data-idx="' + i + '" min="1" max="10"'
            + ' value="' + hang.shuLiang + '">';
        html += '<span class="jin-e-jiao-hu" id="xm-jin-e-' + i + '">0.00</span>';
        html += '<button class="anniu" data-shan="' + i + '">删</button>';
        html += '</div>';
    }
    rongQi.innerHTML = html;

    var xuanZe = rongQi.querySelectorAll('.xm-sel');
    for (var k = 0; k < xuanZe.length; k++) {
        xuanZe[k].onchange = function () {
            var idx = Number(this.getAttribute('data-idx'));
            var xmId = Number(this.value);
            for (var m = 0; m < xiangMuList.length; m++) {
                if (xiangMuList[m].id === xmId) {
                    kaiDanXiangMu[idx].danJia = xiangMuList[m].biaoZhunJia;
                    kaiDanXiangMu[idx].xiangMuMing = xiangMuList[m].xiangMuMing;
                }
            }
            tianXieXiangMuLie();
            suiJiSuanJinE();
        };
    }
    var dj = rongQi.querySelectorAll('.dj-in');
    for (var k2 = 0; k2 < dj.length; k2++) {
        dj[k2].onchange = function () {
            kaiDanXiangMu[Number(this.getAttribute('data-idx'))].danJia =
                this.value === '' ? null : Number(this.value);
            suiJiSuanJinE();
        };
    }
    var sl = rongQi.querySelectorAll('.sl-in');
    for (var k3 = 0; k3 < sl.length; k3++) {
        sl[k3].onchange = function () {
            kaiDanXiangMu[Number(this.getAttribute('data-idx'))].shuLiang =
                Number(this.value);
            suiJiSuanJinE();
        };
    }
    var shan = rongQi.querySelectorAll('[data-shan]');
    for (var k4 = 0; k4 < shan.length; k4++) {
        shan[k4].onclick = function () {
            kaiDanXiangMu.splice(Number(this.getAttribute('data-shan')), 1);
            tianXieXiangMuLie();
            suiJiSuanJinE();
        };
    }
}

async function tianXieHaoCaiLie() {
    var rongQi = document.getElementById('kd-hao-cai-lie');
    if (haoCaiList.length === 0) {
        haoCaiList = await houTaiQingQiu('/haocai/all', 'GET', { zhuangTai: '正常' });
    }
    var html = '';
    for (var i = 0; i < kaiDanHaoCai.length; i++) {
        var hang = kaiDanHaoCai[i];
        html += '<div class="hang">';
        html += '<select class="hc-sel" data-idx="' + i + '">';
        for (var j = 0; j < haoCaiList.length; j++) {
            var hc = haoCaiList[j];
            var xuanZhong = hang.haoCaiId === hc.id ? ' selected' : '';
            html += '<option value="' + hc.id + '"' + xuanZhong + '>' + hc.mingCheng
                + '（库存' + hc.kuCun + '）</option>';
        }
        html += '</select>';
        html += '<input type="number" class="hc-sl" data-idx="' + i + '" min="1"'
            + ' value="' + hang.shuLiang + '">';
        html += '<button class="anniu" data-hc-shan="' + i + '">删</button>';
        html += '</div>';
    }
    rongQi.innerHTML = html;

    var xuanZe = rongQi.querySelectorAll('.hc-sel');
    for (var k = 0; k < xuanZe.length; k++) {
        xuanZe[k].onchange = function () {
            kaiDanHaoCai[Number(this.getAttribute('data-idx'))].haoCaiId =
                Number(this.value);
        };
    }
    var sl = rongQi.querySelectorAll('.hc-sl');
    for (var k2 = 0; k2 < sl.length; k2++) {
        sl[k2].onchange = function () {
            kaiDanHaoCai[Number(this.getAttribute('data-idx'))].shuLiang =
                Number(this.value);
        };
    }
    var shan = rongQi.querySelectorAll('[data-hc-shan]');
    for (var k3 = 0; k3 < shan.length; k3++) {
        shan[k3].onclick = function () {
            kaiDanHaoCai.splice(Number(this.getAttribute('data-hc-shan')), 1);
            tianXieHaoCaiLie();
        };
    }
}

function tianJiaXiangMuHang() {
    if (xiangMuList.length === 0) {
        xianShiMoTaiTiShi('kai-dan-mo-tai', '没有上架的项目，先去服务项目里加', 'shi-bai');
        return;
    }
    kaiDanXiangMu.push({
        xiangMuId: xiangMuList[0].id,
        xiangMuMing: xiangMuList[0].xiangMuMing,
        danJia: xiangMuList[0].biaoZhunJia,
        shuLiang: 1
    });
    tianXieXiangMuLie();
    suiJiSuanJinE();
}

function tianJiaHaoCaiHang() {
    if (haoCaiList.length === 0) {
        xianShiMoTaiTiShi('kai-dan-mo-tai', '没有可用耗材', 'shi-bai');
        return;
    }
    kaiDanHaoCai.push({
        haoCaiId: haoCaiList[0].id,
        shuLiang: 1
    });
    tianXieHaoCaiLie();
}

// 前端先算一遍，让收银员马上看到金额
function suiJiSuanJinE() {
    var yuanJia = 0;
    for (var i = 0; i < kaiDanXiangMu.length; i++) {
        var dj = kaiDanXiangMu[i].danJia || 0;
        var sl = kaiDanXiangMu[i].shuLiang || 0;
        var jinE = dj * sl;
        yuanJia = yuanJia + jinE;
        var suo = document.getElementById('xm-jin-e-' + i);
        if (suo) {
            suo.textContent = yuanGe(jinE);
        }
    }
    yuanJia = Math.round(yuanJia * 100) / 100;
    var zheKou = Number(document.getElementById('kd-zhe-kou').value) || 1;
    var yingShou = Math.round(yuanJia * zheKou * 100) / 100;
    document.getElementById('kd-yuan-jia').textContent = yuanGe(yuanJia);
    document.getElementById('kd-ying-shou').textContent = yuanGe(yingShou);
    document.getElementById('kd-shi-shou').value = yingShou;
}

function shouJuDan() {
    var huiYuanId = document.getElementById('kd-hui-yuan').value;
    var dan = {
        huiYuanId: huiYuanId === '' ? null : Number(huiYuanId),
        guKeXingMing: document.getElementById('kd-gu-ke').value,
        menDianId: Number(document.getElementById('kd-men-dian').value),
        faXingShiId: Number(document.getElementById('kd-fa-xing-shi').value),
        zheKou: Number(document.getElementById('kd-zhe-kou').value),
        shiShou: Number(document.getElementById('kd-shi-shou').value),
        zhiFuFangShi: document.getElementById('kd-zhi-fu').value,
        beiZhu: document.getElementById('kd-bei-zhu').value,
        xiangMuMingXi: [],
        haoCaiMingXi: []
    };
    for (var i = 0; i < kaiDanXiangMu.length; i++) {
        dan.xiangMuMingXi.push({
            xiangMuId: kaiDanXiangMu[i].xiangMuId,
            danJia: kaiDanXiangMu[i].danJia,
            shuLiang: kaiDanXiangMu[i].shuLiang
        });
    }
    for (var j = 0; j < kaiDanHaoCai.length; j++) {
        dan.haoCaiMingXi.push({
            haoCaiId: kaiDanHaoCai[j].haoCaiId,
            shuLiang: kaiDanHaoCai[j].shuLiang
        });
    }
    return dan;
}

// 让后端算一次，两边对得上再提交
async function houTaiSuanJie() {
    var dan = shouJuDan();
    if (dan.xiangMuMingXi.length === 0) {
        xianShiMoTaiTiShi('kai-dan-mo-tai', '至少得加一个项目', 'shi-bai');
        return null;
    }
    try {
        var jieGuo = await houTaiQingQiu('/kaidan/suanjie', 'POST', dan);
        if (jieGuo.chengGong === false) {
            xianShiMoTaiTiShi('kai-dan-mo-tai', jieGuo.xinXi, 'shi-bai');
            return null;
        }
        document.getElementById('kd-yuan-jia').textContent = yuanGe(jieGuo.yuanJiaHeJi);
        document.getElementById('kd-ying-shou').textContent = yuanGe(jieGuo.yingShou);
        return jieGuo;
    } catch (e) {
        chuCuTiShi(e);
        return null;
    }
}

async function queRenShouKuan() {
    if (!document.getElementById('kd-men-dian').value) {
        xianShiMoTaiTiShi('kai-dan-mo-tai', '先选门店', 'shi-bai');
        return;
    }
    if (!document.getElementById('kd-fa-xing-shi').value) {
        xianShiMoTaiTiShi('kai-dan-mo-tai', '先指定发型师', 'shi-bai');
        return;
    }
    var huiYuanId = document.getElementById('kd-hui-yuan').value;
    if (!huiYuanId && !document.getElementById('kd-gu-ke').value) {
        xianShiMoTaiTiShi('kai-dan-mo-tai', '散客得写个名字', 'shi-bai');
        return;
    }
    var dan = shouJuDan();
    try {
        var jieGuo = await houTaiQingQiu('/kaidan/add', 'POST', dan);
        if (jieGuo.chengGong === false) {
            xianShiMoTaiTiShi('kai-dan-mo-tai', jieGuo.xinXi, 'shi-bai');
            return;
        }
        xianShiChengGong(jieGuo.xinXi);
        guanBiMoTai('kai-dan-mo-tai');
        jiaZaiList(1);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kanXiangQing(id) {
    try {
        var jieGuo = await houTaiQingQiu('/kaidan/detail', 'GET', { id: id });
        if (jieGuo.chengGong === false) {
            xianShiShiBai(jieGuo.xinXi);
            return;
        }
        var g = jieGuo.gongDan;
        var touShu = '<div class="xiang"><span class="biao">工单号</span>' + g.gongDanHao
            + '</div>';
        touShu += '<div class="xiang"><span class="biao">顾客</span>' + g.guKeXingMing
            + '</div>';
        touShu += '<div class="xiang"><span class="biao">支付方式</span>' + g.zhiFuFangShi
            + '</div>';
        touShu += '<div class="xiang"><span class="biao">原价合计</span>' + yuanGe(g.yuanJiaHeJi)
            + '</div>';
        touShu += '<div class="xiang"><span class="biao">折扣</span>' + g.zheKou + '</div>';
        touShu += '<div class="xiang"><span class="biao">应收</span>' + yuanGe(g.yingShou)
            + '</div>';
        touShu += '<div class="xiang"><span class="biao">实收</span>' + yuanGe(g.shiShou)
            + '</div>';
        touShu += '<div class="xiang"><span class="biao">开单时间</span>' + g.kaiDanShiJian
            + '</div>';
        touShu += '<div class="xiang"><span class="biao">状态</span>' + zhongLei(g.zhuangTai)
            + '</div>';
        document.getElementById('xq-tou-shu').innerHTML = touShu;

        var meiGe = [
            { shu: 'xiangMuMing' },
            { shu: 'danJia', geShu: true, jingDu: 'shu-zi' },
            { shu: 'shuLiang', jingDu: 'shu-zi' },
            { shu: 'jinE', geShu: true, jingDu: 'shu-zi' }
        ];
        tianXieBiaoGe(document.querySelector('#xq-xiang-mu').closest('table'),
            4, jieGuo.xiangMuMingXi, null, meiGe);
        var meiGe2 = [
            { shu: 'haoCaiMing' },
            { shu: 'danJia', geShu: true, jingDu: 'shu-zi' },
            { shu: 'shuLiang', jingDu: 'shu-zi' },
            { shu: 'jinE', geShu: true, jingDu: 'shu-zi' }
        ];
        tianXieBiaoGe(document.querySelector('#xq-hao-cai').closest('table'),
            4, jieGuo.haoCaiMingXi, null, meiGe2);
        daKaiMoTai('xiang-qing-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

function tuiDan(id) {
    var liYou = prompt('写一下退单原因，方便后面查账');
    if (liYou === null) {
        return;
    }
    queRenShanChu('退掉这张单子', async function () {
        try {
            var jieGuo = await houTaiQingQiu('/kaidan/tuidan', 'POST',
                { gongDanId: id, liYou: liYou });
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('退单成功');
                jiaZaiList(dangQianYe);
            }
        } catch (e) {
            chuCuTiShi(e);
        }
    });
}

document.getElementById('cha-xun-anniu').onclick = function () {
    jiaZaiList(1);
};

document.getElementById('chong-zhi-anniu').onclick = function () {
    document.getElementById('guan-jian-zi').value = '';
    document.getElementById('kai-shi').value = '';
    document.getElementById('jie-shu').value = '';
    document.getElementById('men-dian').value = '';
    document.getElementById('fa-xing-shi').value = '';
    document.getElementById('zhi-fu-fang-shi').value = '';
    document.getElementById('zhuang-tai').value = '';
    jiaZaiList(1);
};

document.getElementById('kai-dan-anniu').onclick = kaiShouYinTai;
document.getElementById('kd-tian-jia-xiang-mu').onclick = tianJiaXiangMuHang;
document.getElementById('kd-tian-jia-hao-cai').onclick = tianJiaHaoCaiHang;
document.getElementById('kd-suan-jie').onclick = houTaiSuanJie;
document.getElementById('kd-bao-cun').onclick = queRenShouKuan;
document.getElementById('kd-zhe-kou').oninput = suiJiSuanJinE;

sheZhiMoTaiGuanBi('kai-dan-mo-tai');
sheZhiMoTaiGuanBi('xiang-qing-mo-tai');

tianXieMenDianXiaLa('men-dian', '全部门店');
tianXieMenDianXiaLa('kd-men-dian', '请选择门店');
tianXieFaXingShiXiaLa('fa-xing-shi', '全部发型师');
tianXieFaXingShiXiaLa('kd-fa-xing-shi', '请选择发型师');

async function tianXieHuiYuanXiaLa() {
    var xuanZe = document.getElementById('kd-hui-yuan');
    var huiYuan = await houTaiQingQiu('/huiyuan/all', 'GET', { zhuangTai: '正常' });
    var html = '<option value="">散客</option>';
    for (var i = 0; i < huiYuan.length; i++) {
        html += '<option value="' + huiYuan[i].id + '">' + huiYuan[i].kaHao + ' '
            + huiYuan[i].xingMing + '（余额' + huiYuan[i].yuE + '）</option>';
    }
    xuanZe.innerHTML = html;
}

tianXieHuiYuanXiaLa();
jiaZaiList(1);
