var dangQianYe = 1;
var dangQianId = null;

async function jiaZaiList(ye) {
    dangQianYe = ye || 1;
    try {
        var jieGuo = await houTaiQingQiu('/xiangmu/list', 'GET', {
            guanJianZi: huoQuXiaLa('guan-jian-zi'),
            fenLei: huoQuXiaLa('fen-lei'),
            zhuangTai: huoQuXiaLa('zhuang-tai'),
            ye: dangQianYe,
            daXiao: 10
        });
        var meiGe = [
            { shu: 'xiangMuBianMa' },
            { shu: 'xiangMuMing' },
            { shu: 'fenLei' },
            { shu: 'biaoZhunJia', geShu: true, jingDu: 'shu-zi' },
            { shu: 'huiYuanJia', geShu: true, jingDu: 'shu-zi' },
            { shu: 'shiChang', jingDu: 'shu-zi' },
            { shu: 'haoCaiChengBen', geShu: true, jingDu: 'shu-zi' },
            { shu: 'zhuangTai', zhongLei: true },
            { shu: 'shuoMing' },
            {
                caoZuo: function (hang) {
                    var btn = '<button class="anniu lan" onclick="kaiBianJi(' + hang.id + ')">编辑</button>';
                    if (hang.zhuangTai === '上架') {
                        btn = btn + '<button class="anniu" onclick="gaiZhuangTai(' + hang.id
                            + ',\'下架\')">下架</button>';
                    } else {
                        btn = btn + '<button class="anniu" onclick="gaiZhuangTai(' + hang.id
                            + ',\'上架\')">上架</button>';
                    }
                    return btn;
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#xiang-mu-biao').closest('table'),
            10, jieGuo.rows, null, meiGe);
        tianXieFenYe(document.querySelector('.fen-ye'), jieGuo, jiaZaiList);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kaiBianJi(id) {
    dangQianId = id;
    try {
        var x = await houTaiQingQiu('/xiangmu/detail', 'GET', { id: id });
        if (!x) {
            xianShiShiBai('这条记录已经不在了');
            return;
        }
        qingKongBiaoDan('tian-jia-mo-tai');
        tianBiaoDan('tian-jia-mo-tai', {
            xiangMuBianMa: x.xiangMuBianMa,
            xiangMuMing: x.xiangMuMing,
            fenLei: x.fenLei,
            biaoZhunJia: x.biaoZhunJia,
            huiYuanJia: x.huiYuanJia,
            shiChang: x.shiChang,
            haoCaiChengBen: x.haoCaiChengBen,
            zhuangTai: x.zhuangTai,
            shuoMing: x.shuoMing
        });
        moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '编辑项目';
        daKaiMoTai('tian-jia-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiXinZeng() {
    dangQianId = null;
    qingKongBiaoDan('tian-jia-mo-tai');
    moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '新增项目';
    daKaiMoTai('tian-jia-mo-tai');
}

async function baoCun() {
    var shuJu = huoQuBiaoDan('tian-jia-mo-tai');
    if (!shuJu.xiangMuBianMa) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '项目编码得填', 'shi-bai');
        return;
    }
    if (!shuJu.xiangMuMing) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '项目名称得填', 'shi-bai');
        return;
    }
    if (!shuJu.biaoZhunJia || shuJu.biaoZhunJia <= 0) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '标准价要大于0', 'shi-bai');
        return;
    }
    if (!shuJu.huiYuanJia || shuJu.huiYuanJia <= 0) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '会员价要大于0', 'shi-bai');
        return;
    }
    if (shuJu.huiYuanJia > shuJu.biaoZhunJia) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '会员价不能高于标准价', 'shi-bai');
        return;
    }
    try {
        if (dangQianId) {
            shuJu.id = dangQianId;
            var jieGuo = await houTaiQingQiu('/xiangmu/update', 'PUT', shuJu);
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('改好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(dangQianYe);
            }
        } else {
            var jieGuo2 = await houTaiQingQiu('/xiangmu/add', 'POST', shuJu);
            if (jieXiJieGuo(jieGuo2)) {
                xianShiChengGong('项目加好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(1);
            }
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function gaiZhuangTai(id, zhuangTai) {
    try {
        var jieGuo = await houTaiQingQiu('/xiangmu/zhuangtai', 'POST',
            { id: id, zhuangTai: zhuangTai });
        if (jieXiJieGuo(jieGuo)) {
            xianShiChengGong('已经' + zhuangTai + '了');
            jiaZaiList(dangQianYe);
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

function shanChuXiangMu(id) {
    queRenShanChu('删掉这个项目', async function () {
        try {
            var jieGuo = await houTaiQingQiu('/xiangmu/delete', 'DELETE', { id: id });
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('删掉了');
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
    document.getElementById('fen-lei').value = '';
    document.getElementById('zhuang-tai').value = '';
    jiaZaiList(1);
};

document.getElementById('tian-jia-anniu').onclick = kaiXinZeng;
document.getElementById('bao-cun-anniu').onclick = baoCun;

sheZhiMoTaiGuanBi('tian-jia-mo-tai');

jiaZaiList(1);
