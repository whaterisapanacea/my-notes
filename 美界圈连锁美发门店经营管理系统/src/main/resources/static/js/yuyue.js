var dangQianYe = 1;
var dangQianId = null;

async function jiaZaiList(ye) {
    dangQianYe = ye || 1;
    var canShu = {
        guanJianZi: huoQuXiaLa('guan-jian-zi'),
        kaiShi: huoQuXiaLa('kai-shi') ? huoQuXiaLa('kai-shi') + ' 00:00:00' : '',
        jieShu: huoQuXiaLa('jie-shu') ? huoQuXiaLa('jie-shu') + ' 23:59:59' : '',
        menDianId: huoQuXiaLa('men-dian'),
        faXingShiId: huoQuXiaLa('fa-xing-shi'),
        zhuangTai: huoQuXiaLa('zhuang-tai'),
        ye: dangQianYe,
        daXiao: 10
    };
    try {
        var jieGuo = await houTaiQingQiu('/yuyue/list', 'GET', canShu);
        var meiGe = [
            { shu: 'yuYueHao' },
            { shu: 'guKeXingMing' },
            { shu: 'guKeDianHua' },
            { shu: 'menDianMing' },
            { shu: 'faXingShiXingMing' },
            { shu: 'xiangMuMing' },
            { shu: 'gongWeiHao' },
            { shu: 'yuYueShiJian', zhongLei: false },
            { shu: 'yuJiShiChang', jingDu: 'shu-zi' },
            { shu: 'zhuangTai', zhongLei: true },
            {
                caoZuo: function (hang) {
                    var btn = '<button class="anniu lan" onclick="kaiBianJi(' + hang.id + ')">编辑</button>';
                    if (hang.zhuangTai === '待确认') {
                        btn = btn + '<button class="anniu" onclick="gaiZhuangTai(' + hang.id
                            + ',\'已确认\')">确认</button>';
                    } else if (hang.zhuangTai === '已确认') {
                        btn = btn + '<button class="anniu" onclick="gaiZhuangTai(' + hang.id
                            + ',\'已到店\')">到店</button>';
                    } else if (hang.zhuangTai === '已到店') {
                        btn = btn + '<button class="anniu" onclick="gaiZhuangTai(' + hang.id
                            + ',\'已完成\')">完成</button>';
                    }
                    if (hang.zhuangTai !== '已完成' && hang.zhuangTai !== '已取消') {
                        btn = btn + '<button class="anniu" onclick="quXiaoYuYue(' + hang.id
                            + ')">取消</button>';
                    }
                    return btn;
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#yu-yue-biao').closest('table'),
            11, jieGuo.rows, null, meiGe);
        tianXieFenYe(document.querySelector('.fen-ye'), jieGuo, jiaZaiList);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kaiBianJi(id) {
    dangQianId = id;
    try {
        var y = await houTaiQingQiu('/yuyue/detail', 'GET', { id: id });
        if (!y) {
            xianShiShiBai('这条预约已经不在了');
            return;
        }
        qingKongBiaoDan('tian-jia-mo-tai');
        var shiJian = y.yuYueShiJian ? y.yuYueShiJian.substring(0, 16) : '';
        tianBiaoDan('tian-jia-mo-tai', {
            guKeXingMing: y.guKeXingMing,
            guKeDianHua: y.guKeDianHua,
            menDianId: y.menDianId,
            faXingShiId: y.faXingShiId,
            xiangMuId: y.xiangMuId,
            gongWeiHao: y.gongWeiHao,
            yuYueShiJian: shiJian,
            yuJiShiChang: y.yuJiShiChang,
            zhuangTai: y.zhuangTai,
            beiZhu: y.beiZhu
        });
        moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '编辑预约';
        daKaiMoTai('tian-jia-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiXinZeng() {
    dangQianId = null;
    qingKongBiaoDan('tian-jia-mo-tai');
    var xianzai = new Date();
    xianzai.setHours(xianzai.getHours() + 2);
    var shi = xianzai.getFullYear() + '-'
        + ('0' + (xianzai.getMonth() + 1)).slice(-2) + '-'
        + ('0' + xianzai.getDate()).slice(-2) + 'T'
        + ('0' + xianzai.getHours()).slice(-2) + ':'
        + ('0' + xianzai.getMinutes()).slice(-2);
    document.querySelector('[name=yuYueShiJian]').value = shi;
    moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '新增预约';
    daKaiMoTai('tian-jia-mo-tai');
}

async function baoCun() {
    var shuJu = huoQuBiaoDan('tian-jia-mo-tai');
    if (!shuJu.guKeXingMing) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '顾客姓名得填', 'shi-bai');
        return;
    }
    if (!shuJu.guKeDianHua || !/^1[3-9]\d{9}$/.test(shuJu.guKeDianHua)) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '顾客手机号填11位，1开头', 'shi-bai');
        return;
    }
    if (!shuJu.menDianId || !shuJu.faXingShiId) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '门店和发型师都要选', 'shi-bai');
        return;
    }
    if (!shuJu.yuYueShiJian) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '预约时间得选', 'shi-bai');
        return;
    }
    if (!shuJu.gongWeiHao) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '工位号得填', 'shi-bai');
        return;
    }
    shuJu.yuYueShiJian = benDiShiJian(shuJu.yuYueShiJian);
    try {
        if (dangQianId) {
            shuJu.id = dangQianId;
            var jieGuo = await houTaiQingQiu('/yuyue/update', 'PUT', shuJu);
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('改好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(dangQianYe);
            }
        } else {
            var jieGuo2 = await houTaiQingQiu('/yuyue/add', 'POST', shuJu);
            if (jieXiJieGuo(jieGuo2)) {
                xianShiChengGong('预约加好了');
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
        var jieGuo = await houTaiQingQiu('/yuyue/status', 'POST', { id: id, zhuangTai: zhuangTai });
        if (jieXiJieGuo(jieGuo)) {
            xianShiChengGong('状态改成' + zhuangTai + '了');
            jiaZaiList(dangQianYe);
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

function quXiaoYuYue(id) {
    queRenShanChu('取消这条预约', async function () {
        try {
            var jieGuo = await houTaiQingQiu('/yuyue/status', 'POST',
                { id: id, zhuangTai: '已取消' });
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('已经取消了');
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
    document.getElementById('zhuang-tai').value = '';
    jiaZaiList(1);
};

document.getElementById('tian-jia-anniu').onclick = kaiXinZeng;
document.getElementById('bao-cun-anniu').onclick = baoCun;

// 换门店的时候发型师跟着换一批
document.getElementById('biao-men-dian').onchange = function () {
    tianXieFaXingShiXiaLa('biao-fa-xing-shi', '请选择发型师', this.value);
};

sheZhiMoTaiGuanBi('tian-jia-mo-tai');

tianXieMenDianXiaLa('men-dian', '全部门店');
tianXieMenDianXiaLa('biao-men-dian', '请选择门店');
tianXieFaXingShiXiaLa('fa-xing-shi', '全部发型师');
tianXieFaXingShiXiaLa('biao-fa-xing-shi', '请选择发型师');

async function tianXieXiangMuXiaLa() {
    var xuanZe = document.getElementById('biao-xiang-mu');
    var xiangMu = await houTaiQingQiu('/xiangmu/shangjia', 'GET');
    var html = '<option value="">暂不指定</option>';
    for (var i = 0; i < xiangMu.length; i++) {
        html += '<option value="' + xiangMu[i].id + '">' + xiangMu[i].xiangMuMing
            + '（' + xiangMu[i].fenLei + '）</option>';
    }
    xuanZe.innerHTML = html;
}

tianXieXiangMuXiaLa();
jiaZaiList(1);
