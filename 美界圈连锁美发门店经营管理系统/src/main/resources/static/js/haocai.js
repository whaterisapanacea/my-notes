var dangQianYe = 1;
var dangQianId = null;
var liuShuiHaoCaiId = null;
var liuShuiXianYou = 0;

async function jiaZaiList(ye) {
    dangQianYe = ye || 1;
    try {
        var jieGuo = await houTaiQingQiu('/haocai/list', 'GET', {
            guanJianZi: huoQuXiaLa('guan-jian-zi'),
            fenLei: huoQuXiaLa('fen-lei'),
            menDianId: huoQuXiaLa('men-dian'),
            zhuangTai: huoQuXiaLa('zhuang-tai'),
            diKuCun: huoQuXiaLa('di-ku-cun'),
            ye: dangQianYe,
            daXiao: 10
        });
        var meiGe = [
            { shu: 'haoCaiBianMa' },
            { shu: 'mingCheng' },
            { shu: 'fenLei' },
            { shu: 'kuCun', jingDu: 'shu-zi' },
            { shu: 'anQuanKuCun', jingDu: 'shu-zi' },
            { shu: 'danWei' },
            { shu: 'jinJia', geShu: true, jingDu: 'shu-zi' },
            { shu: 'gongYingShang' },
            { shu: 'menDianMing' },
            { shu: 'zhuangTai', zhongLei: true },
            {
                caoZuo: function (hang) {
                    var btn = '<button class="anniu zhu" onclick="kaiLiuShui(' + hang.id
                        + ',' + hang.kuCun + ')">出入库</button>';
                    btn = btn + '<button class="anniu lan" onclick="kaiBianJi(' + hang.id
                        + ')">编辑</button>';
                    btn = btn + '<button class="anniu" onclick="kanLiuShui(' + hang.id
                        + ')">流水</button>';
                    return btn;
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#hao-cai-biao').closest('table'),
            11, jieGuo.rows, null, meiGe);

        // 库存低于安全线的标一下，让人一眼看到
        var hangShu = document.querySelectorAll('#hao-cai-biao tr');
        for (var i = 0; i < hangShu.length; i++) {
            var ke = hangShu[i].querySelectorAll('td');
            if (ke.length >= 5) {
                var kuCun = Number(ke[3].innerText.replace(/,/g, ''));
                var anQuan = Number(ke[4].innerText.replace(/,/g, ''));
                if (!isNaN(kuCun) && !isNaN(anQuan) && kuCun <= anQuan) {
                    ke[3].innerHTML = '<span class="yin-xiang">' + kuCun + '</span>';
                }
            }
        }
        tianXieFenYe(document.querySelector('.fen-ye'), jieGuo, jiaZaiList);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kaiBianJi(id) {
    dangQianId = id;
    try {
        var h = await houTaiQingQiu('/haocai/detail', 'GET', { id: id });
        if (!h) {
            xianShiShiBai('这条记录已经不在了');
            return;
        }
        qingKongBiaoDan('tian-jia-mo-tai');
        tianBiaoDan('tian-jia-mo-tai', {
            haoCaiBianMa: h.haoCaiBianMa,
            mingCheng: h.mingCheng,
            fenLei: h.fenLei,
            danWei: h.danWei,
            anQuanKuCun: h.anQuanKuCun,
            jinJia: h.jinJia,
            gongYingShang: h.gongYingShang,
            menDianId: h.menDianId,
            zhuangTai: h.zhuangTai
        });
        moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '编辑耗材';
        daKaiMoTai('tian-jia-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiXinZeng() {
    dangQianId = null;
    qingKongBiaoDan('tian-jia-mo-tai');
    moTaiNeiXianShiTiShi('tian-jia-mo-tai');
    document.getElementById('mo-tai-biao-ti').textContent = '新增耗材';
    daKaiMoTai('tian-jia-mo-tai');
}

async function baoCun() {
    var shuJu = huoQuBiaoDan('tian-jia-mo-tai');
    if (!shuJu.haoCaiBianMa) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '编码得填', 'shi-bai');
        return;
    }
    if (!shuJu.mingCheng) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '名称得填', 'shi-bai');
        return;
    }
    if (!shuJu.menDianId) {
        xianShiMoTaiTiShi('tian-jia-mo-tai', '选一下所属门店', 'shi-bai');
        return;
    }
    try {
        if (dangQianId) {
            shuJu.id = dangQianId;
            var jieGuo = await houTaiQingQiu('/haocai/update', 'PUT', shuJu);
            if (jieXiJieGuo(jieGuo)) {
                xianShiChengGong('改好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(dangQianYe);
            }
        } else {
            var jieGuo2 = await houTaiQingQiu('/haocai/add', 'POST', shuJu);
            if (jieXiJieGuo(jieGuo2)) {
                xianShiChengGong('耗材加好了');
                guanBiMoTai('tian-jia-mo-tai');
                jiaZaiList(1);
            }
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

function kaiLiuShui(id, kuCun) {
    liuShuiHaoCaiId = id;
    liuShuiXianYou = kuCun;
    document.getElementById('ls-lei-xing').value = '入库';
    document.getElementById('ls-shu-liang').value = 1;
    document.getElementById('ls-cao-zuo-ren').value = '';
    document.getElementById('ls-bei-zhu').value = '';
    document.getElementById('ls-xian-yu').textContent = '当前库存 ' + kuCun;
    moTaiNeiXianShiTiShi('liu-shui-mo-tai');
    daKaiMoTai('liu-shui-mo-tai');
}

async function queRenLiuShui() {
    var shuLiang = Number(document.getElementById('ls-shu-liang').value);
    if (!shuLiang || shuLiang < 1) {
        xianShiShiBai('数量要大于0');
        return;
    }
    var leiXing = document.getElementById('ls-lei-xing').value;
    var canShu = {
        haoCaiId: liuShuiHaoCaiId,
        shuLiang: shuLiang,
        caoZuoRen: document.getElementById('ls-cao-zuo-ren').value,
        beiZhu: document.getElementById('ls-bei-zhu').value
    };
    try {
        var jieGuo;
        if (leiXing === '入库') {
            jieGuo = await houTaiQingQiu('/haocai/ruku', 'POST', canShu);
        } else {
            jieGuo = await houTaiQingQiu('/haocai/chuku', 'POST', canShu);
        }
        if (jieXiJieGuo(jieGuo)) {
            xianShiChengGong(jieGuo.xinXi);
            guanBiMoTai('liu-shui-mo-tai');
            jiaZaiList(dangQianYe);
        }
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function kanLiuShui(id) {
    try {
        var jieGuo = await houTaiQingQiu('/haocai/liushui', 'GET',
            { haoCaiId: id, ye: 1, daXiao: 50 });
        var meiGe = [
            { shu: 'leiXing', zhongLei: true },
            { shu: 'shuLiang', jingDu: 'shu-zi' },
            { shu: 'qianKuCun', jingDu: 'shu-zi' },
            { shu: 'houKuCun', jingDu: 'shu-zi' },
            { shu: 'guanLianGongDan' },
            { shu: 'caoZuoRen' },
            { shu: 'chuangJianShiJian' }
        ];
        tianXieBiaoGe(document.querySelector('#liu-shui-biao').closest('table'),
            7, jieGuo.rows, null, meiGe);
        daKaiMoTai('ji-lu-mo-tai');
    } catch (e) {
        chuCuTiShi(e);
    }
}

document.getElementById('cha-xun-anniu').onclick = function () {
    jiaZaiList(1);
};

document.getElementById('chong-zhi-anniu').onclick = function () {
    document.getElementById('guan-jian-zi').value = '';
    document.getElementById('fen-lei').value = '';
    document.getElementById('men-dian').value = '';
    document.getElementById('zhuang-tai').value = '';
    document.getElementById('di-ku-cun').value = 'false';
    jiaZaiList(1);
};

document.getElementById('tian-jia-anniu').onclick = kaiXinZeng;
document.getElementById('bao-cun-anniu').onclick = baoCun;
document.getElementById('ls-bao-cun').onclick = queRenLiuShui;

sheZhiMoTaiGuanBi('tian-jia-mo-tai');
sheZhiMoTaiGuanBi('liu-shui-mo-tai');
sheZhiMoTaiGuanBi('ji-lu-mo-tai');

tianXieMenDianXiaLa('men-dian', '全部门店');
tianXieMenDianXiaLa('biao-men-dian', '请选择门店');
jiaZaiList(1);
