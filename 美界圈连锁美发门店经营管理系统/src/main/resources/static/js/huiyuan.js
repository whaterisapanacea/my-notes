var dangQianYe = 1;
var dangQianId = null;
var chongZhiHuiYuanId = null;

async function jiaZaiList(ye) {
    dangQianYe = ye || 1;
    try {
        var jieGuo = await houTaiQingQiu('/huiyuan/list', 'GET', {
            guanJianZi: huoQuXiaLa('guan-jian-zi'),
            dengJi: huoQuXiaLa('deng-ji'),
            menDianId: huoQuXiaLa('men-dian'),
            zhuangTai: huoQuXiaLa('zhuang-tai'),
            ye: dangQianYe,
            daXiao: 10
        });
        var meiGe = [
            { shu: 'kaHao' },
            { shu: 'xingMing' },
            { shu: 'dianHua' },
            { shu: 'dengJi', zhongLei: true },
            { shu: 'yuE', geShu: true, jingDu: 'shu-zi' },
            { shu: 'leiJiChongZhi', geShu: true, jingDu: 'shu-zi' },
            { shu: 'leiJiXiaoFei', geShu: true, jingDu: 'shu-zi' },
            { shu: 'menDianMing' },
            { shu: 'kaiKaRiQi' },
            { shu: 'zhuangTai', zhongLei: true },
            {
                caoZuo: function (hang) {
                    var btn = '<button class="anniu zhu" onclick="kaiChongZhi(' + hang.id
                        + ')">充值</button>';
                    btn = btn + '<button class="anniu lan" onclick="kaiBianJi(' + hang.id
                        + ')">编辑</button>';
                    btn = btn + '<button class="anniu" onclick="kanLiuShui(' + hang.id
                        + ')">流水</button>';
                    if (hang.zhuangTai === '正常') {
                        btn = btn + '<button class="anniu" onclick="dongJieHuiYuan(' + hang.id
                            + ')">冻结</button>';
                    } else {
                        btn = btn + '<button class="anniu" onclick="dongJieHuiYuan(' + hang.id
                            + ')">解冻</button>';
                    }
                    return btn;
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#hui-yuan-biao').closest('table'),
            11, jieGuo.rows, null, meiGe);
        tianXieFenYe(document.querySelector('.fen-ye'), jieGuo, jiaZaiList);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kaiBianJi(id) {
    dangQianId = id;
    try {
        var h = await houTaiQingQiu('/huiyuan/detail', 'GET', { id: id });
        if (!h) {
            xianShiShiBai('这个会员不存在了');
            return;
        }
        qingKongBiaoDan('tian-jia-mo-tai');
        tianBiaoDan('tian-jia-mo-tai', {
            xingMing: h.xingMing,
            dianHua: h.dianHua,
            menDianId: h.menDianId,
            dengJi: h.dengJi,
            kaiKaRiQi: h.kaiKaRiQi,
            zhuangTai: h.zhuangTai
        });
        moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '编辑会员';
        daKaiMoTai('tian-jia-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiXinZeng() {
    dangQianId = null;
    qingKongBiaoDan('tian-jia-mo-tai');
    document.querySelector('[name=kaiKaRiQi]').value = jinTian();
    document.getElementById('mo-tai-biao-ti').textContent = '开新卡';
    daKaiMoTai('tian-jia-mo-tai');
}

async function baoCun() {
    var shuJu = huoQuBiaoDan('tian-jia-mo-tai');
    if (!shuJu.xingMing) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '姓名得填', 'shi-bai');
        return;
    }
    if (!shuJu.dianHua || !/^1[3-9]\d{9}$/.test(shuJu.dianHua)) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '手机号填11位，1开头', 'shi-bai');
        return;
    }
    if (!shuJu.menDianId) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '选一下开卡门店', 'shi-bai');
        return;
    }
    try {
        if (dangQianId) {
            shuJu.id = dangQianId;
            var jieGuo = await houTaiQingQiu('/huiyuan/update', 'PUT', shuJu);
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('改好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(dangQianYe);
            }
        } else {
            var jieGuo2 = await houTaiQingQiu('/huiyuan/add', 'POST', shuJu);
            if (jieXiJieGuo(jieGuo2)) {
                xianShiChengGong('卡开好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(1);
            }
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiChongZhi(id) {
    chongZhiHuiYuanId = id;
    document.getElementById('chong-zhi-jin-e').value = '';
    document.getElementById('chong-zhi-zeng-song').value = '';
    document.getElementById('chong-zhi-ti-shi').style.display = 'none';
    moTaiNeiXianShiTiShi('chong-zhi-mo-tai');
    daKaiMoTai('chong-zhi-mo-tai');
}

async function queRenChongZhi() {
    var jinE = Number(document.getElementById('chong-zhi-jin-e').value);
    if (!jinE || jinE < 1 || jinE > 50000) {
        xianShiShiBai('充值金额填1到50000之间');
        return;
    }
    var zengSong = document.getElementById('chong-zhi-zeng-song').value;
    var dan = {
        huiYuanId: chongZhiHuiYuanId,
        jinE: jinE,
        zengSongJinE: zengSong === '' ? null : Number(zengSong),
        zhiFuFangShi: document.getElementById('chong-zhi-zhi-fu').value,
        caoZuoRen: document.getElementById('chong-zhi-cao-zuo-ren').value
    };
    try {
        var jieGuo = await houTaiQingQiu('/huiyuan/chongzhi', 'POST', dan);
        if (jieGuo.chengGong === false) {
            var tiShi = document.getElementById('chong-zhi-ti-shi');
            tiShi.className = 'ti-shi xian-shi shi-bai';
            tiShi.style.display = 'block';
            tiShi.textContent = jieGuo.xinXi;
            return;
        }
        xianShiChengGong(jieGuo.xinXi);
        guanBiMoTai('chong-zhi-mo-tai');
        jiaZaiList(dangQianYe);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kanLiuShui(id) {
    try {
        var chongZhi = await houTaiQingQiu('/huiyuan/chongzhi/list', 'GET',
            { huiYuanId: id, ye: 1, daXiao: 50 });
        var meiGe = [
            { shu: 'chongZhiJinE', geShu: true, jingDu: 'shu-zi' },
            { shu: 'zengSongJinE', geShu: true, jingDu: 'shu-zi' },
            {
                caoZuo: function (hang) {
                    return yuanGe(Number(hang.chongZhiJinE) + Number(hang.zengSongJinE));
                }
            },
            { shu: 'zhiFuFangShi' },
            { shu: 'caoZuoRen' },
            { shu: 'chuangJianShiJian' }
        ];
        tianXieBiaoGe(document.querySelector('#chong-zhi-biao').closest('table'),
            6, chongZhi.rows, null, meiGe);

        var xiaoFei = await houTaiQingQiu('/huiyuan/xiaofei/list', 'GET', { huiYuanId: id });
        var meiGe2 = [
            { shu: 'gongDanHao' },
            { shu: 'xiaoFeiJinE', geShu: true, jingDu: 'shu-zi' },
            { shu: 'yuEAfter', geShu: true, jingDu: 'shu-zi' },
            { shu: 'chuangJianShiJian' }
        ];
        tianXieBiaoGe(document.querySelector('#xiao-fei-biao').closest('table'),
            4, xiaoFei, null, meiGe2);
        daKaiMoTai('liu-shui-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function dongJieHuiYuan(id) {
    var zhuangTai = '冻结';
    try {
        var h = await houTaiQingQiu('/huiyuan/detail', 'GET', { id: id });
        if (h && h.zhuangTai === '冻结') {
            zhuangTai = '正常';
        }
    } catch (e) {
        chuCuTiShi(e);
        return;
    }
    queRenShanChu(zhuangTai === '冻结' ? '冻结这张卡' : '解冻这张卡', async function () {
        try {
            var jieGuo = await houTaiQingQiu('/huiyuan/dongjie', 'POST',
                { id: id, zhuangTai: zhuangTai });
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('已经' + zhuangTai + '了');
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
    document.getElementById('deng-ji').value = '';
    document.getElementById('men-dian').value = '';
    document.getElementById('zhuang-tai').value = '';
    jiaZaiList(1);
};

document.getElementById('tian-jia-anniu').onclick = kaiXinZeng;
document.getElementById('bao-cun-anniu').onclick = baoCun;
document.getElementById('chong-zhi-baocun').onclick = queRenChongZhi;

sheZhiMoTaiGuanBi('tian-jia-mo-tai');
sheZhiMoTaiGuanBi('chong-zhi-mo-tai');
sheZhiMoTaiGuanBi('liu-shui-mo-tai');

tianXieMenDianXiaLa('men-dian', '全部门店');
tianXieMenDianXiaLa('biao-men-dian', '请选择门店');
jiaZaiList(1);
