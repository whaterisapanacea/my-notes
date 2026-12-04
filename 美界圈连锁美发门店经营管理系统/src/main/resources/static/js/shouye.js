async function jiaZaiGaiKuang() {
    try {
        var shuJu = await houTaiQingQiu('/shouye/gaikuang', 'GET');
        document.getElementById('jt-kd').textContent = shuJu.jinTianKaiDanShu;
        document.getElementById('jt-ss').innerHTML = yuanGe(shuJu.jinTianShiShou)
            + '<span class="shu-zhi dan-wei">元</span>';
        document.getElementById('jt-yy').textContent = shuJu.jinTianYuYueShu;
        document.getElementById('jt-dk').textContent = shuJu.diKuCunShu;
        document.getElementById('jt-hy').textContent = shuJu.huiYuanShu;
        document.getElementById('jt-fxs').textContent = shuJu.faXingShiShu;
        tianXieYuYue(shuJu.jinTianYuYue);
        tianXieJiChuShuJu(shuJu);
    } catch (e) {
        chuCuTiShi(e);
    }
}

async function jiaZaiZuiJinKaiDan() {
    try {
        var shuJu = await houTaiQingQiu('/shouye/zuijin', 'GET', { shuLiang: 8 });
        var meiGe = [
            { shu: 'gongDanHao' },
            { shu: 'guKeXingMing' },
            { shu: 'menDianMing' },
            { shu: 'faXingShiXingMing' },
            { shu: 'yingShou', geShu: true, jingDu: 'shu-zi' },
            { shu: 'zhiFuFangShi' },
            { shu: 'zhuangTai', zhongLei: true }
        ];
        tianXieBiaoGe(document.querySelector('#zui-jin-biao').closest('table'),
            8, shuJu, null, meiGe);
    } catch (e) {
        chuCuTiShi(e);
    }
}

function tianXieYuYue(yuYueList) {
    var rongQi = document.getElementById('jin-ri-yu-yue');
    if (!yuYueList || yuYueList.length === 0) {
        rongQi.innerHTML = '<div class="kong-zhuang-tai">'
            + '<span class="biao-shi">今天没有预约</span>前台可以歇会儿了</div>';
        return;
    }
    var html = '<div class="lie-biao">';
    for (var i = 0; i < yuYueList.length; i++) {
        var y = yuYueList[i];
        var shiJian = y.yuYueShiJian ? y.yuYueShiJian.substring(11, 16) : '--:--';
        html += '<div class="xiang">';
        html += '<div class="biao">' + shiJian + ' · ' + y.gongWeiHao + ' 工位</div>';
        html += '<div class="zhi">' + y.guKeXingMing + '　'
            + '<span class="lian-jie">' + y.faXingShiXingMing + '</span></div>';
        html += '<div class="lei">' + y.menDianMing + '</div>';
        html += '</div>';
    }
    html += '</div>';
    rongQi.innerHTML = html;
}

function tianXieJiChuShuJu(shuJu) {
    var rongQi = document.getElementById('ji-chu-shu-ju');
    var html = '';
    var xiangMuShu = shuJu.xiangMuShu;
    var menDianShu = 3;
    html += '<div class="xiang"><div class="biao">服务项目</div>';
    html += '<div class="zhi">' + xiangMuShu + ' 个</div>';
    html += '<div class="lei">剪发、染发、烫发、护理、造型</div></div>';
    html += '<div class="xiang"><div class="biao">连锁门店</div>';
    html += '<div class="zhi">' + menDianShu + ' 家</div>';
    html += '<div class="lei">中山路旗舰店 / 湖里万达店 / 集美银泰店</div></div>';
    rongQi.innerHTML = html;
}

jiaZaiGaiKuang();
jiaZaiZuiJinKaiDan();
