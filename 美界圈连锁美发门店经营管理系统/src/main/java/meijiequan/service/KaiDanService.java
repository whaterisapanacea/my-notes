package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.GongDanDao;
import meijiequan.dao.HaoCaiDao;
import meijiequan.dao.HuiYuanDao;
import meijiequan.dao.XiangMuDao;
import meijiequan.dao.XiTongPeiZhiDao;
import meijiequan.model.GongDan;
import meijiequan.model.HaoCai;
import meijiequan.model.HaoCaiLiuShui;
import meijiequan.model.HuiYuan;
import meijiequan.model.KaiDanDan;
import meijiequan.model.KaiDanHaoCaiMingXi;
import meijiequan.model.KaiDanXiangMuMingXi;
import meijiequan.model.XiaoFeiLiuShui;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class KaiDanService {

    private final GongDanDao gongDanDao;
    private final XiangMuDao xiangMuDao;
    private final HuiYuanDao huiYuanDao;
    private final HaoCaiDao haoCaiDao;
    private final XiTongPeiZhiDao peiZhiDao;

    public KaiDanService(GongDanDao gongDanDao, XiangMuDao xiangMuDao,
                         HuiYuanDao huiYuanDao, HaoCaiDao haoCaiDao,
                         XiTongPeiZhiDao peiZhiDao) {
        this.gongDanDao = gongDanDao;
        this.xiangMuDao = xiangMuDao;
        this.huiYuanDao = huiYuanDao;
        this.haoCaiDao = haoCaiDao;
        this.peiZhiDao = peiZhiDao;
    }

    public Map<String, Object> chaXunList(String kaiShi, String jieShu, Integer menDianId,
                                          Integer faXingShiId, String zhiFuFangShi,
                                          String zhuangTai, String guanJianZi,
                                          int ye, int daXiao) {
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<Map<String, Object>> rows = gongDanDao.chaXunList(kaiShi, jieShu, menDianId,
                faXingShiId, zhiFuFangShi, zhuangTai, guanJianZi, ye, daXiao);
        long zongShu = gongDanDao.chaXunZongShu(kaiShi, jieShu, menDianId, faXingShiId,
                zhiFuFangShi, zhuangTai, guanJianZi);
        return TongYongHuanZhuang.fenYe(rows, zongShu, ye, daXiao);
    }

    public Map<String, Object> chaXunDetail(int id) {
        GongDan g = gongDanDao.chaXunById(id);
        if (g == null) {
            return TongYongHuanZhuang.shiBai("这张单子不存在");
        }
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("gongDan", g);
        map.put("xiangMuMingXi", gongDanDao.chaXunXiangMuMingXi(id));
        map.put("haoCaiMingXi", gongDanDao.chaXunHaoCaiMingXi(id));
        return map;
    }

    // 前端先把价格算出来跟后端对一遍，对得上才让提交
    public Map<String, Object> suanJie(KaiDanDan dan) {
        if (dan == null || dan.getXiangMuMingXi() == null || dan.getXiangMuMingXi().isEmpty()) {
            return TongYongHuanZhuang.shiBai("至少得选一个服务项目");
        }
        BigDecimal yuanJia = BigDecimal.ZERO;
        List<Map<String, Object>> xiangMuList = new ArrayList<Map<String, Object>>();
        for (int i = 0; i < dan.getXiangMuMingXi().size(); i++) {
            KaiDanXiangMuMingXi mx = dan.getXiangMuMingXi().get(i);
            if (mx.getXiangMuId() == null) {
                return TongYongHuanZhuang.shiBai("有项目没选");
            }
            Map<String, Object> xm = xiangMuDao.chaXunKaiDanYong(id(mx));
            if (xm == null) {
                return TongYongHuanZhuang.shiBai("项目不存在了");
            }
            if (!"上架".equals(xm.get("zhuangTai"))) {
                return TongYongHuanZhuang.shiBai(
                        xm.get("xiangMuMing") + " 已经下架了，换一个吧");
            }
            int sl = mx.getShuLiang() == null ? 1 : mx.getShuLiang();
            if (sl < 1 || sl > 10) {
                return TongYongHuanZhuang.shiBai("项目数量填1到10之间");
            }
            BigDecimal danJia = mx.getDanJia();
            if (danJia == null) {
                danJia = ShuJuGongJu.liangWei(xm.get("biaoZhunJia"));
            }
            if (danJia.doubleValue() < 0) {
                return TongYongHuanZhuang.shiBai("单价不能为负");
            }
            BigDecimal jinE = danJia.multiply(new BigDecimal(sl))
                    .setScale(2, RoundingMode.HALF_UP);
            yuanJia = yuanJia.add(jinE);
            Map<String, Object> hang = new HashMap<String, Object>();
            hang.put("xiangMuId", mx.getXiangMuId());
            hang.put("xiangMuMing", xm.get("xiangMuMing"));
            hang.put("danJia", danJia);
            hang.put("shuLiang", sl);
            hang.put("jinE", jinE);
            xiangMuList.add(hang);
        }
        BigDecimal zheKou = dan.getZheKou() == null ? BigDecimal.ONE : dan.getZheKou();
        if (zheKou.doubleValue() < 0.5 || zheKou.doubleValue() > 1) {
            return TongYongHuanZhuang.shiBai("折扣填0.5到1之间");
        }
        BigDecimal yingShou = yuanJia.multiply(zheKou).setScale(2, RoundingMode.HALF_UP);
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("yuanJiaHeJi", yuanJia);
        map.put("zheKou", zheKou);
        map.put("yingShou", yingShou);
        map.put("xiangMuMingXi", xiangMuList);
        return map;
    }

    private int id(KaiDanXiangMuMingXi mx) {
        return mx.getXiangMuId();
    }

    @Transactional
    public Map<String, Object> kaiDan(KaiDanDan dan) {
        if (dan == null) {
            return TongYongHuanZhuang.shiBai("没有开单内容");
        }
        if (dan.getMenDianId() == null) {
            return TongYongHuanZhuang.shiBai("得先选门店");
        }
        if (dan.getFaXingShiId() == null) {
            return TongYongHuanZhuang.shiBai("得先指定发型师");
        }
        HuiYuan hy = null;
        if (dan.getHuiYuanId() != null) {
            hy = huiYuanDao.chaXunById(dan.getHuiYuanId());
            if (hy == null) {
                return TongYongHuanZhuang.shiBai("这个会员不存在了");
            }
            if ("冻结".equals(hy.getZhuangTai())) {
                return TongYongHuanZhuang.shiBai("这张卡冻结了，不能开单");
            }
        } else {
            if (dan.getGuKeXingMing() == null || dan.getGuKeXingMing().trim().isEmpty()) {
                return TongYongHuanZhuang.shiBai("散客得写个名字");
            }
        }
        Map<String, Object> suan = suanJie(dan);
        if (suan.get("chengGong") != null) {
            return suan;
        }
        BigDecimal yuanJia = (BigDecimal) suan.get("yuanJiaHeJi");
        BigDecimal zheKou = (BigDecimal) suan.get("zheKou");
        BigDecimal yingShou = (BigDecimal) suan.get("yingShou");
        BigDecimal shiShou = dan.getShiShou() == null ? yingShou : dan.getShiShou();
        if (shiShou.doubleValue() < yingShou.doubleValue()) {
            return TongYongHuanZhuang.shiBai(
                    "实收 " + shiShou + " 比应收 " + yingShou + " 少，不对");
        }
        String zhiFu = dan.getZhiFuFangShi();
        if (zhiFu == null || zhiFu.trim().isEmpty()) {
            zhiFu = "现金";
        }
        if ("储值卡".equals(zhiFu)) {
            if (hy == null) {
                return TongYongHuanZhuang.shiBai("储值卡支付得先选会员");
            }
            if (hy.getYuE().doubleValue() < yingShou.doubleValue()) {
                return TongYongHuanZhuang.shiBai(
                        "卡里只剩 " + hy.getYuE() + " 元，不够付 " + yingShou + " 元");
            }
        }
        // 耗材库存先查一遍，别等扣的时候才发现不够
        List<KaiDanHaoCaiMingXi> haoCaiList = dan.getHaoCaiMingXi();
        if (haoCaiList != null) {
            for (int i = 0; i < haoCaiList.size(); i++) {
                KaiDanHaoCaiMingXi hc = haoCaiList.get(i);
                if (hc.getHaoCaiId() == null) {
                    return TongYongHuanZhuang.shiBai("耗材明细里有没选的项目");
                }
                if (hc.getShuLiang() == null || hc.getShuLiang() < 1) {
                    return TongYongHuanZhuang.shiBai("耗材用量要大于0");
                }
                HaoCai h = haoCaiDao.chaXunById(hc.getHaoCaiId());
                if (h == null) {
                    return TongYongHuanZhuang.shiBai("耗材不存在了");
                }
                if (hc.getShuLiang() > h.getKuCun()) {
                    return TongYongHuanZhuang.shiBai(
                            h.getMingCheng() + " 库存只剩 " + h.getKuCun()
                                    + " " + h.getDanWei() + "，不够用");
                }
            }
        }

        GongDan g = new GongDan();
        g.setGongDanHao(shengChengGongDanHao());
        g.setHuiYuanId(hy == null ? null : hy.getId());
        g.setGuKeXingMing(hy == null ? dan.getGuKeXingMing().trim() : hy.getXingMing());
        g.setMenDianId(dan.getMenDianId());
        g.setFaXingShiId(dan.getFaXingShiId());
        g.setYuanJiaHeJi(yuanJia);
        g.setZheKou(zheKou);
        g.setYingShou(yingShou);
        g.setShiShou(shiShou);
        g.setZhiFuFangShi(zhiFu);
        g.setZhuangTai("已收款");
        g.setBeiZhu(dan.getBeiZhu());
        g.setKaiDanShiJian(LocalDateTime.now());
        gongDanDao.tianJia(g);

        List<Map<String, Object>> xmList = (List<Map<String, Object>>) suan.get("xiangMuMingXi");
        for (int i = 0; i < xmList.size(); i++) {
            Map<String, Object> hang = xmList.get(i);
            gongDanDao.tianJiaXiangMuMingXi(g.getId(), (Integer) hang.get("xiangMuId"),
                    (String) hang.get("xiangMuMing"), (BigDecimal) hang.get("danJia"),
                    (Integer) hang.get("shuLiang"), (BigDecimal) hang.get("jinE"));
        }

        if (haoCaiList != null) {
            for (int i = 0; i < haoCaiList.size(); i++) {
                KaiDanHaoCaiMingXi hc = haoCaiList.get(i);
                HaoCai h = haoCaiDao.chaXunById(hc.getHaoCaiId());
                int qian = h.getKuCun();
                int hou = qian - hc.getShuLiang();
                BigDecimal danJia = h.getJinJia();
                BigDecimal jinE = danJia.multiply(new BigDecimal(hc.getShuLiang()))
                        .setScale(2, RoundingMode.HALF_UP);
                gongDanDao.tianJiaHaoCaiMingXi(g.getId(), h.getId(), h.getMingCheng(),
                        danJia, hc.getShuLiang(), jinE);
                haoCaiDao.gengXinKuCun(h.getId(), hou);
                HaoCaiLiuShui ls = new HaoCaiLiuShui();
                ls.setHaoCaiId(h.getId());
                ls.setLeiXing("出库");
                ls.setShuLiang(hc.getShuLiang());
                ls.setQianKuCun(qian);
                ls.setHouKuCun(hou);
                ls.setGuanLianGongDan(g.getGongDanHao());
                ls.setCaoZuoRen("收银开单");
                haoCaiDao.tianJiaLiuShui(ls);
            }
        }

        if ("储值卡".equals(zhiFu) && hy != null) {
            BigDecimal yuEAfter = hy.getYuE().subtract(yingShou);
            huiYuanDao.gengXinYuE(hy.getId(), yuEAfter);
            huiYuanDao.zengJiaLeiJiXiaoFei(hy.getId(), yingShou);
            XiaoFeiLiuShui ls = new XiaoFeiLiuShui();
            ls.setHuiYuanId(hy.getId());
            ls.setGongDanHao(g.getGongDanHao());
            ls.setXiaoFeiJinE(yingShou);
            ls.setYuEAfter(yuEAfter);
            huiYuanDao.tianJiaXiaoFeiLiuShui(ls);
        }

        Map<String, Object> map = new HashMap<String, Object>();
        map.put("gongDanId", g.getId());
        map.put("gongDanHao", g.getGongDanHao());
        map.put("yuanJiaHeJi", yuanJia);
        map.put("yingShou", yingShou);
        map.put("shiShou", shiShou);
        map.put("xinXi", "开单成功，工单号 " + g.getGongDanHao());
        return map;
    }

    @Transactional
    public Map<String, Object> tuiDan(int gongDanId, String liYou) {
        GongDan g = gongDanDao.chaXunById(gongDanId);
        if (g == null) {
            return TongYongHuanZhuang.shiBai("这张单子不存在");
        }
        if ("已退单".equals(g.getZhuangTai())) {
            return TongYongHuanZhuang.shiBai("这张单已经退过了");
        }
        if (!"已收款".equals(g.getZhuangTai())) {
            return TongYongHuanZhuang.shiBai("只有已收款的单子能退");
        }
        if ("储值卡".equals(g.getZhiFuFangShi()) && g.getHuiYuanId() != null) {
            HuiYuan hy = huiYuanDao.chaXunById(g.getHuiYuanId());
            if (hy != null) {
                BigDecimal yuEAfter = hy.getYuE().add(g.getYingShou());
                huiYuanDao.gengXinYuE(hy.getId(), yuEAfter);
                huiYuanDao.jianLeiJiXiaoFei(hy.getId(), g.getYingShou());
            }
        }
        List<Map<String, Object>> hcList = gongDanDao.chaXunHaoCaiMingXi(gongDanId);
        for (int i = 0; i < hcList.size(); i++) {
            Map<String, Object> hang = hcList.get(i);
            int haoCaiId = (Integer) hang.get("haoCaiId");
            int shuLiang = (Integer) hang.get("shuLiang");
            HaoCai h = haoCaiDao.chaXunById(haoCaiId);
            if (h == null) {
                continue;
            }
            int qian = h.getKuCun();
            int hou = qian + shuLiang;
            haoCaiDao.gengXinKuCun(haoCaiId, hou);
            HaoCaiLiuShui ls = new HaoCaiLiuShui();
            ls.setHaoCaiId(haoCaiId);
            ls.setLeiXing("入库");
            ls.setShuLiang(shuLiang);
            ls.setQianKuCun(qian);
            ls.setHouKuCun(hou);
            ls.setGuanLianGongDan(g.getGongDanHao());
            ls.setCaoZuoRen("退单退回");
            haoCaiDao.tianJiaLiuShui(ls);
        }
        if (liYou != null && !liYou.trim().isEmpty()) {
            String beiZhu = g.getBeiZhu();
            if (beiZhu == null) {
                beiZhu = "";
            }
            gongDanDao.gengXinBeiZhu(gongDanId, beiZhu + " 退单原因：" + liYou.trim());
        }
        gongDanDao.gaiZhuangTai(gongDanId, "已退单");
        return TongYongHuanZhuang.chengGong("退单成功，工单号 " + g.getGongDanHao());
    }

    // 工单号 GD+yyyyMMdd+4位序号
    private String shengChengGongDanHao() {
        DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyyyMMdd");
        String tou = "GD" + LocalDateTime.now().format(fmt);
        int xu = gongDanDao.chaXunGongDanHaoShu(tou) + 1;
        String hao = tou + String.format("%04d", xu);
        int fu = 0;
        while (fu < 100 && gongDanDao.gongDanHaoCunZai(hao)) {
            xu = xu + 1;
            hao = tou + String.format("%04d", xu);
            fu = fu + 1;
        }
        return hao;
    }

    // 金卡以上开单默认折扣，配置里能改
    public BigDecimal chaXunHuiYuanZheKou() {
        String zhi = peiZhiDao.chaXianPeiZhiZhi("hui_yuan_zhe_kou");
        BigDecimal b = new BigDecimal("0.90");
        if (zhi != null) {
            try {
                b = new BigDecimal(zhi.trim());
            } catch (Exception e) {
                b = new BigDecimal("0.90");
            }
        }
        return b;
    }
}
