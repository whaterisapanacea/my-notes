var dangQianYe = 1;
var dangQianId = null;
var neiZhiJian = [];
var menDianId = null;

async function jiaZaiList(ye) {
    dangQianYe = ye || 1;
    try {
        var jieGuo = await houTaiQingQiu('/peizhi/list', 'GET', {
            guanJianZi: huoQuXiaLa('guan-jian-zi'),
            fenZu: huoQuXiaLa('fen-zu'),
            ye: dangQianYe,
            daXiao: 20
        });
        neiZhiJian = jieGuo.neiZhiJian || [];
        var meiGe = [
            { shu: 'peiZhiJian' },
            { shu: 'peiZhiMing' },
            { shu: 'peiZhiZhi' },
            { shu: 'fenZu' },
            { shu: 'shuoMing' },
            { shu: 'gengXinShiJian' },
            {
                caoZuo: function (hang) {
                    var btn = '<button class="anniu lan" onclick="kaiBianJi(' + hang.id + ')">编辑</button>';
                    if (neiZhiJian.indexOf(hang.peiZhiJian) >= 0) {
                        return btn + '<span class="lian-jie">内置</span>';
                    }
                    return btn + '<button class="anniu" onclick="shanChuPeiZhi(' + hang.id
                        + ')">删除</button>';
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#pei-zhi-biao').closest('table'),
            7, jieGuo.rows, null, meiGe);
        tianXieFenYe(document.querySelector('.fen-ye'), jieGuo, jiaZaiList);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kaiBianJi(id) {
    dangQianId = id;
    try {
        var p = await houTaiQingQiu('/peizhi/detail', 'GET', { id: id });
        if (!p) {
            xianShiShiBai('这条配置已经不在了');
            return;
        }
        qingKongBiaoDan('tian-jia-mo-tai');
        tianBiaoDan('tian-jia-mo-tai', {
            peiZhiJian: p.peiZhiJian,
            peiZhiMing: p.peiZhiMing,
            peiZhiZhi: p.peiZhiZhi,
            fenZu: p.fenZu,
            shuoMing: p.shuoMing
        });
        // 键不让改，别的模块都靠这个键取值
        document.querySelector('[name=peiZhiJian]').readOnly = true;
        moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '编辑配置';
        daKaiMoTai('tian-jia-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiXinZeng() {
    dangQianId = null;
    qingKongBiaoDan('tian-jia-mo-tai');
    document.querySelector('[name=peiZhiJian]').readOnly = false;
    moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '新增配置';
    daKaiMoTai('tian-jia-mo-tai');
}

async function baoCun() {
    var shuJu = huoQuBiaoDan('tian-jia-mo-tai');
    if (!shuJu.peiZhiJian) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '配置键得填', 'shi-bai');
        return;
    }
    if (!/^[a-z][a-z0-9_]*$/.test(shuJu.peiZhiJian)) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '配置键只能是小写字母、数字和下划线，开头得是字母', 'shi-bai');
        return;
    }
    if (!shuJu.peiZhiMing) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '配置名称得填', 'shi-bai');
        return;
    }
    if (!shuJu.peiZhiZhi) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '配置值得填', 'shi-bai');
        return;
    }
    try {
        if (dangQianId) {
            shuJu.id = dangQianId;
            var jieGuo = await houTaiQingQiu('/peizhi/update', 'PUT', shuJu);
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('改好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(dangQianYe);
            }
        } else {
            var jieGuo2 = await houTaiQingQiu('/peizhi/add', 'POST', shuJu);
            if (jieXiJieGuo(jieGuo2)) {
                xianShiChengGong('配置加好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(1);
            }
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

function shanChuPeiZhi(id) {
    queRenShanChu('删掉这条配置', async function () {
        try {
            var jieGuo = await houTaiQingQiu('/peizhi/delete', 'DELETE', { id: id });
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('删掉了');
                jiaZaiList(dangQianYe);
            }
        } catch (e) {
            chuCuTiShi(e);
        }
    });
}

async function jiaZaiMenDian() {
    try {
        var menDian = await houTaiQingQiu('/mendian/list', 'GET');
        var meiGe = [
            { shu: 'menDianMing' },
            { shu: 'diZhi' },
            { shu: 'dianHua' },
            { shu: 'dianZhang' },
            { shu: 'yingYeShiJian' },
            { shu: 'gongWeiShu', jingDu: 'shu-zi' },
            { shu: 'zhuangTai', zhongLei: true },
            {
                caoZuo: function (hang) {
                    var btn = '<button class="anniu lan" onclick="kaiBianMenDian(' + hang.id
                        + ')">编辑</button>';
                    if (hang.zhuangTai === '营业中') {
                        btn = btn + '<button class="anniu" onclick="gaiMenDianZhuangTai('
                            + hang.id + ',\'停业\')">停业</button>';
                    } else {
                        btn = btn + '<button class="anniu" onclick="gaiMenDianZhuangTai('
                            + hang.id + ',\'营业中\')">复业</button>';
                    }
                    return btn;
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#men-dian-biao').closest('table'),
            8, menDian, null, meiGe);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kaiBianMenDian(id) {
    menDianId = id;
    try {
        var m = await houTaiQingQiu('/mendian/detail', 'GET', { id: id });
        if (!m) {
            xianShiShiBai('这家店不在了');
            return;
        }
        qingKongBiaoDan('men-dian-mo-tai');
        tianBiaoDan('men-dian-mo-tai', {
            menDianMing: m.menDianMing,
            diZhi: m.diZhi,
            dianHua: m.dianHua,
            dianZhang: m.dianZhang,
            yingYeShiJian: m.yingYeShiJian,
            gongWeiShu: m.gongWeiShu,
            zhuangTai: m.zhuangTai
        });
        moTaiNeiXianShiTiShi('men-dian-mo-tai');
    document.getElementById('md-mo-tai-biao-ti').textContent = '编辑门店';
        daKaiMoTai('men-dian-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiXinMenDian() {
    menDianId = null;
    qingKongBiaoDan('men-dian-mo-tai');
    moTaiNeiXianShiTiShi('men-dian-mo-tai');
    document.getElementById('md-mo-tai-biao-ti').textContent = '新增门店';
    daKaiMoTai('men-dian-mo-tai');
}

async function baoCunMenDian() {
    var shuJu = huoQuBiaoDan('men-dian-mo-tai');
    if (!shuJu.menDianMing) {
        xianShiShiBai('门店名称得填');
        return;
    }
    try {
        if (menDianId) {
            shuJu.id = menDianId;
            var jieGuo = await houTaiQingQiu('/mendian/update', 'PUT', shuJu);
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('改好了');
                guanBiMoTai('men-dian-mo-tai');
                jiaZaiMenDian();
            }
        } else {
            var jieGuo2 = await houTaiQingQiu('/mendian/add', 'POST', shuJu);
            if (jieXiJieGuo(jieGuo2)) {
                xianShiChengGong('门店加好了');
                guanBiMoTai('men-dian-mo-tai');
                jiaZaiMenDian();
            }
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function gaiMenDianZhuangTai(id, zhuangTai) {
    try {
        var jieGuo = await houTaiQingQiu('/mendian/zhuangtai', 'POST',
            { id: id, zhuangTai: zhuangTai });
        if (jieXiJieGuo(jieGuo)) {
            xianShiChengGong('已经' + zhuangTai + '了');
            jiaZaiMenDian();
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
    document.getElementById('fen-zu').value = '';
    jiaZaiList(1);
};

document.getElementById('tian-jia-anniu').onclick = kaiXinZeng;
document.getElementById('bao-cun-anniu').onclick = baoCun;
document.getElementById('men-dian-tian-jia').onclick = kaiXinMenDian;
document.getElementById('md-bao-cun').onclick = baoCunMenDian;

sheZhiMoTaiGuanBi('tian-jia-mo-tai');
sheZhiMoTaiGuanBi('men-dian-mo-tai');

jiaZaiList(1);
jiaZaiMenDian();
