var dangQianYe = 1;
var pingJiaGongDanId = null;
var xingXingFen = 0;

async function jiaZaiList(ye) {
    dangQianYe = ye || 1;
    try {
        var jieGuo = await houTaiQingQiu('/gongdan/list', 'GET', {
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
            { shu: 'huiYuanKaHao' },
            { shu: 'menDianMing' },
            { shu: 'faXingShiXingMing' },
            { shu: 'shiShou', geShu: true, jingDu: 'shu-zi' },
            { shu: 'zhiFuFangShi' },
            {
                caoZuo: function (hang) {
                    if (!hang.pingFen) {
                        return '-';
                    }
                    var xing = '';
                    for (var i = 0; i < 5; i++) {
                        xing = xing + (i < hang.pingFen ? '★' : '☆');
                    }
                    return '<span class="yin-xiang">' + xing + '</span>';
                }
            },
            { shu: 'pingJia' },
            { shu: 'zhuangTai', zhongLei: true },
            { shu: 'kaiDanShiJian' },
            {
                caoZuo: function (hang) {
                    var btn = '<button class="anniu lan" onclick="kanXiangQing(' + hang.id
                        + ')">明细</button>';
                    if (hang.zhuangTai === '已收款') {
                        btn = btn + '<button class="anniu zhu" onclick="kaiPingJia(' + hang.id
                            + ')">评价</button>';
                    }
                    return btn;
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#gong-dan-biao').closest('table'),
            12, jieGuo.rows, null, meiGe);
        tianXieFenYe(document.querySelector('.fen-ye'), jieGuo, jiaZaiList);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kanXiangQing(id) {
    try {
        var jieGuo = await houTaiQingQiu('/gongdan/detail', 'GET', { id: id });
        if (jieGuo.chengGong === false) {
            xianShiShiBai(jieGuo.xinXi);
            return;
        }
        var g = jieGuo.gongDan;
        var touShu = '';
        touShu += '<div class="xiang"><span class="biao">工单号</span>' + g.gongDanHao + '</div>';
        touShu += '<div class="xiang"><span class="biao">顾客</span>' + g.guKeXingMing + '</div>';
        touShu += '<div class="xiang"><span class="biao">门店</span>' + g.menDianId + '</div>';
        touShu += '<div class="xiang"><span class="biao">原价</span>' + yuanGe(g.yuanJiaHeJi) + '</div>';
        touShu += '<div class="xiang"><span class="biao">折扣</span>' + g.zheKou + '</div>';
        touShu += '<div class="xiang"><span class="biao">应收</span>' + yuanGe(g.yingShou) + '</div>';
        touShu += '<div class="xiang"><span class="biao">实收</span>' + yuanGe(g.shiShou) + '</div>';
        touShu += '<div class="xiang"><span class="biao">支付方式</span>' + g.zhiFuFangShi + '</div>';
        touShu += '<div class="xiang"><span class="biao">开单时间</span>' + g.kaiDanShiJian + '</div>';
        if (g.beiZhu) {
            touShu += '<div class="xiang"><span class="biao">备注</span>' + g.beiZhu + '</div>';
        }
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

function kaiPingJia(id) {
    pingJiaGongDanId = id;
    xingXingFen = 0;
    tianXingXing(0);
    document.getElementById('pj-nei-rong').value = '';
    moTaiNeiXianShiTiShi('ping-jia-mo-tai');
    daKaiMoTai('ping-jia-mo-tai');
}

function tianXingXing(fen) {
    xingXingFen = fen;
    var xing = document.querySelectorAll('#xing-xing span');
    for (var i = 0; i < xing.length; i++) {
        var dian = Number(xing[i].getAttribute('data-fen'));
        if (dian <= fen) {
            xing[i].className = 'dian-liang';
        } else {
            xing[i].className = '';
        }
    }
}

async function baoCunPingJia() {
    if (xingXingFen < 1) {
        xianShiShiBai('给个评分吧');
        return;
    }
    try {
        var jieGuo = await houTaiQingQiu('/gongdan/pingjia', 'POST', {
            gongDanId: pingJiaGongDanId,
            pingFen: xingXingFen,
            pingJia: document.getElementById('pj-nei-rong').value
        });
        if (jieXiJieGuo(jieGuo)) {
            xianShiChengGong('评价记下了');
            guanBiMoTai('ping-jia-mo-tai');
            jiaZaiList(dangQianYe);
        }
    } catch (e) {
        chuCuTiShi(e);
    }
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

document.getElementById('pj-bao-cun').onclick = baoCunPingJia;

var xingSpan = document.querySelectorAll('#xing-xing span');
for (var i = 0; i < xingSpan.length; i++) {
    xingSpan[i].onclick = function () {
        tianXingXing(Number(this.getAttribute('data-fen')));
    };
}

sheZhiMoTaiGuanBi('xiang-qing-mo-tai');
sheZhiMoTaiGuanBi('ping-jia-mo-tai');

tianXieMenDianXiaLa('men-dian', '全部门店');
tianXieFaXingShiXiaLa('fa-xing-shi', '全部发型师');
jiaZaiList(1);
