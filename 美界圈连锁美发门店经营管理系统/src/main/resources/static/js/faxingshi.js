var dangQianYe = 1;
var dangQianId = null;

async function jiaZaiList(ye) {
    dangQianYe = ye || 1;
    var canShu = {
        guanJianZi: huoQuXiaLa('guan-jian-zi'),
        menDianId: huoQuXiaLa('men-dian'),
        zhiJi: huoQuXiaLa('zhi-ji'),
        zhuangTai: huoQuXiaLa('zhuang-tai'),
        ye: dangQianYe,
        daXiao: 10
    };
    try {
        var jieGuo = await houTaiQingQiu('/faxingshi/list', 'GET', canShu);
        var meiGe = [
            { shu: 'gongHao' },
            { shu: 'xingMing' },
            { shu: 'dianHua' },
            { shu: 'zhiJi' },
            { shu: 'shanChang' },
            { shu: 'menDianMing' },
            { shu: 'tiCheng', geShu: true, jingDu: 'shu-zi' },
            { shu: 'ruZhiRiQi' },
            { shu: 'zhuangTai', zhongLei: true },
            {
                caoZuo: function (hang) {
                    return '<button class="anniu lan" onclick="kaiBianJi(' + hang.id + ')">编辑</button>'
                        + '<button class="anniu" onclick="shanChuFaXingShi(' + hang.id + ')">删除</button>';
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#fa-xing-shi-biao').closest('table'),
            10, jieGuo.rows, null, meiGe);
        tianXieFenYe(document.querySelector('.fen-ye'), jieGuo, jiaZaiList);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kaiBianJi(id) {
    dangQianId = id;
    try {
        var x = await houTaiQingQiu('/faxingshi/detail', 'GET', { id: id });
        if (!x) {
            xianShiShiBai('这条记录已经不在了');
            return;
        }
        qingKongBiaoDan('tian-jia-mo-tai');
        tianBiaoDan('tian-jia-mo-tai', {
            gongHao: x.gongHao,
            xingMing: x.xingMing,
            dianHua: x.dianHua,
            menDianId: x.menDianId,
            zhiJi: x.zhiJi,
            tiCheng: x.tiCheng,
            ruZhiRiQi: x.ruZhiRiQi,
            zhuangTai: x.zhuangTai,
            shanChang: x.shanChang,
            beiZhu: x.beiZhu
        });
        moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '编辑发型师';
        daKaiMoTai('tian-jia-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiXinZeng() {
    dangQianId = null;
    qingKongBiaoDan('tian-jia-mo-tai');
    moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '新增发型师';
    document.querySelector('[name=ruZhiRiQi]').value = jinTian();
    daKaiMoTai('tian-jia-mo-tai');
}

async function baoCun() {
    var shuJu = huoQuBiaoDan('tian-jia-mo-tai');
    if (shuJu.gongHao === '' || shuJu.gongHao === undefined) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '工号得填', 'shi-bai');
        return;
    }
    if (shuJu.xingMing === '' || shuJu.xingMing === undefined) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '姓名得填', 'shi-bai');
        return;
    }
    if (!shuJu.dianHua || !/^1[3-9]\d{9}$/.test(shuJu.dianHua)) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '手机号填11位，1开头', 'shi-bai');
        return;
    }
    if (!shuJu.menDianId) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '选一下所属门店', 'shi-bai');
        return;
    }
    try {
        if (dangQianId) {
            shuJu.id = dangQianId;
            var jieGuo = await houTaiQingQiu('/faxingshi/update', 'PUT', shuJu);
            if (jieGuo && jieGuo.chengGong === false) {
                xianShiMoTaiTiShi('tian-jia-mo-tai', jieGuo.xinXi, 'shi-bai');
                return;
            }
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('改好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(dangQianYe);
            }
        } else {
            var jieGuo2 = await houTaiQingQiu('/faxingshi/add', 'POST', shuJu);
            if (jieGuo2 && jieGuo2.chengGong === false) {
                xianShiMoTaiTiShi('tian-jia-mo-tai', jieGuo2.xinXi, 'shi-bai');
                return;
            }
            if (jieXiJieGuo(jieGuo2)) {
                xianShiChengGong('发型师加好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(1);
            }
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

function shanChuFaXingShi(id) {
    queRenShanChu('删掉这位发型师', async function () {
        try {
            var jieGuo = await houTaiQingQiu('/faxingshi/delete', 'DELETE', { id: id });
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('删掉了');
                jiaZaiList(dangQianYe);
            }
        } catch (e) {
            chuCuTiShi(e);
        }
    });
}

// 职级换了默认提成跟着变，但改过之后就不动了
async function suiZhiJiGengXinTiCheng() {
    var zhiJi = document.getElementById('biao-zhi-ji').value;
    if (dangQianId) {
        return;
    }
    var zhiCheng = document.querySelector('[name=tiCheng]');
    if (zhiCheng.value !== '' && zhiCheng.dataset.shouDong === '1') {
        return;
    }
    var lv = await houTaiQingQiu('/faxingshi/moRenTiCheng', 'GET', { zhiJi: zhiJi });
    zhiCheng.value = lv;
    zhiCheng.dataset.shouDong = '0';
}

document.getElementById('cha-xun-anniu').onclick = function () {
    jiaZaiList(1);
};

document.getElementById('chong-zhi-anniu').onclick = function () {
    document.getElementById('guan-jian-zi').value = '';
    document.getElementById('men-dian').value = '';
    document.getElementById('zhi-ji').value = '';
    document.getElementById('zhuang-tai').value = '';
    jiaZaiList(1);
};

document.getElementById('tian-jia-anniu').onclick = kaiXinZeng;
document.getElementById('bao-cun-anniu').onclick = baoCun;
document.getElementById('biao-zhi-ji').onchange = suiZhiJiGengXinTiCheng;

document.querySelector('[name=tiCheng]').addEventListener('input', function () {
    this.dataset.shouDong = '1';
});

document.getElementById('guan-jian-zi').addEventListener('keydown', function (e) {
    if (e.key === 'Enter') {
        jiaZaiList(1);
    }
});

sheZhiMoTaiGuanBi('tian-jia-mo-tai');

tianXieMenDianXiaLa('men-dian', '全部门店');
tianXieMenDianXiaLa('biao-men-dian', '请选择门店');
jiaZaiList(1);
