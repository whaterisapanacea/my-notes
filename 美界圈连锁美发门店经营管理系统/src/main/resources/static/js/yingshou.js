async function jiaZaiTongJi() {
    var canShu = {
        kaiShi: huoQuXiaLa('kai-shi'),
        jieShu: huoQuXiaLa('jie-shu'),
        menDianId: huoQuXiaLa('men-dian')
    };
    try {
        var zongHe = await houTaiQingQiu('/yingshou/summary', 'GET', canShu);
        var z = zongHe.zongHe;
        document.getElementById('zh-kai-dan').textContent = z.kaiDanShu;
        document.getElementById('zh-shi-shou').innerHTML = yuanGe(z.shiShouHeJi)
            + '<span class="shu-zhi dan-wei">元</span>';
        document.getElementById('zh-yuan-jia').innerHTML = yuanGe(z.yuanJiaHeJi)
            + '<span class="shu-zhi dan-wei">元</span>';
        document.getElementById('zh-hao-cai').innerHTML = yuanGe(z.haoCaiChengBen)
            + '<span class="shu-zhi dan-wei">元</span>';
        document.getElementById('zh-chong-zhi').innerHTML = yuanGe(z.chongZhiHeJi)
            + '<span class="shu-zhi dan-wei">元</span>';
        document.getElementById('zh-tui-dan').textContent = z.tuiDanShu;

        var menDian = await houTaiQingQiu('/yingshou/mendian', 'GET', canShu);
        var meiGe = [
            { shu: 'menDianMing' },
            { shu: 'kaiDanShu', jingDu: 'shu-zi' },
            { shu: 'yuanJiaHeJi', geShu: true, jingDu: 'shu-zi' },
            { shu: 'shiShouHeJi', geShu: true, jingDu: 'shu-zi' },
            {
                caoZuo: function (hang) {
                    var ke = Number(hang.kaiDanShu);
                    if (!ke) {
                        return '-';
                    }
                    return yuanGe(Number(hang.shiShouHeJi) / ke);
                }
            }
        ];
        tianXieBiaoGe(document.querySelector('#men-dian-biao').closest('table'),
            5, menDian, null, meiGe);

        var xiangMu = await houTaiQingQiu('/yingshou/xiangmu', 'GET', canShu);
        var meiGe2 = [
            { shu: 'fenLei' },
            { shu: 'kaiDanShu', jingDu: 'shu-zi' },
            { shu: 'shuLiangHeJi', jingDu: 'shu-zi' },
            { shu: 'jinEHeJi', geShu: true, jingDu: 'shu-zi' },
            { shu: 'zhanBi', jingDu: 'shu-zi' }
        ];
        tianXieBiaoGe(document.querySelector('#xiang-mu-biao').closest('table'),
            5, xiangMu, null, meiGe2);

        var zhiFu = await houTaiQingQiu('/yingshou/zhifufangshi', 'GET', canShu);
        var meiGe3 = [
            { shu: 'zhiFuFangShi' },
            { shu: 'kaiDanShu', jingDu: 'shu-zi' },
            { shu: 'shiShouHeJi', geShu: true, jingDu: 'shu-zi' }
        ];
        tianXieBiaoGe(document.querySelector('#zhi-fu-biao').closest('table'),
            3, zhiFu, null, meiGe3);

        var faXingShi = await houTaiQingQiu('/yingshou/faxingshi', 'GET', canShu);
        var meiGe4 = [
            { shu: 'xingMing' },
            { shu: 'zhiJi' },
            { shu: 'menDianMing' },
            { shu: 'kaiDanShu', jingDu: 'shu-zi' },
            { shu: 'shiShouHeJi', geShu: true, jingDu: 'shu-zi' },
            { shu: 'tiChengHeJi', geShu: true, jingDu: 'shu-zi' }
        ];
        tianXieBiaoGe(document.querySelector('#fa-xing-shi-biao').closest('table'),
            6, faXingShi, null, meiGe4);

        var quZhou = await houTaiQingQiu('/yingshou/trend', 'GET', canShu);
        huaQuZhouTu(quZhou);
    } catch (e) {
        chuCuTiShi(e);
    }
}

// 柱状图自己画，省得引第三方库
function huaQuZhouTu(shuJu) {
    var huaBu = document.getElementById('qu-zhou-tu');
    var ctx = huaBu.getContext('2d');
    var kuanDu = huaBu.parentElement.clientWidth - 30;
    var gaoDu = 220;
    huaBu.width = kuanDu;
    huaBu.height = gaoDu;
    ctx.clearRect(0, 0, kuanDu, gaoDu);

    if (!shuJu || shuJu.length === 0) {
        ctx.fillStyle = '#8b95a1';
        ctx.font = '13px "Microsoft YaHei"';
        ctx.textAlign = 'center';
        ctx.fillText('这段时间没有开单记录', kuanDu / 2, gaoDu / 2);
        document.getElementById('qu-zhou-shuo').textContent = '';
        return;
    }

    var zuiDa = 0;
    for (var i = 0; i < shuJu.length; i++) {
        var v = Number(shuJu[i].shiShouHeJi);
        if (v > zuiDa) {
            zuiDa = v;
        }
    }
    if (zuiDa <= 0) {
        zuiDa = 100;
    }
    var zhou = 40;
    var diBu = 30;
    var yongGao = gaoDu - zhou - diBu;
    var zhuJian = kuanDu / shuJu.length;
    var zhuKuan = zhuJian * 0.6;

    // 横向网格线
    ctx.strokeStyle = '#eceef0';
    ctx.lineWidth = 1;
    ctx.font = '11px "Microsoft YaHei"';
    ctx.fillStyle = '#8b95a1';
    ctx.textAlign = 'right';
    for (var g = 0; g <= 4; g++) {
        var gao = zhou + yongGao - yongGao * g / 4;
        ctx.beginPath();
        ctx.moveTo(45, gao);
        ctx.lineTo(kuanDu, gao);
        ctx.stroke();
        ctx.fillText(Math.round(zuiDa * g / 4), 40, gao + 4);
    }

    for (var j = 0; j < shuJu.length; j++) {
        var zhi = Number(shuJu[j].shiShouHeJi);
        var gaoDu2 = yongGao * zhi / zuiDa;
        var x = 45 + zhuJian * j + (zhuJian - zhuKuan) / 2;
        var y = zhou + yongGao - gaoDu2;
        ctx.fillStyle = '#b8332e';
        ctx.fillRect(x, y, zhuKuan, gaoDu2);
        ctx.fillStyle = '#5b6470';
        ctx.textAlign = 'center';
        var riQi = String(shuJu[j].riQi).substring(5);
        if (shuJu.length <= 12 || j % 2 === 0) {
            ctx.fillText(riQi, x + zhuKuan / 2, gaoDu - 10);
        }
    }
    document.getElementById('qu-zhou-shuo').textContent =
        '共 ' + shuJu.length + ' 天有开单，最高一天 ' + yuanGe(zuiDa) + ' 元';
}

document.getElementById('cha-xun-anniu').onclick = function () {
    jiaZaiTongJi();
};

document.getElementById('chong-zhi-anniu').onclick = function () {
    document.getElementById('kai-shi').value = tuiTian(29);
    document.getElementById('jie-shu').value = jinTian();
    document.getElementById('men-dian').value = '';
    jiaZaiTongJi();
};

window.addEventListener('resize', function () {
    jiaZaiTongJi();
});

tianXieMenDianXiaLa('men-dian', '全部门店');
document.getElementById('kai-shi').value = tuiTian(29);
document.getElementById('jie-shu').value = jinTian();
jiaZaiTongJi();
