package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.HuiYuanDao;
import meijiequan.dao.XiTongPeiZhiDao;
import meijiequan.model.ChongZhiDan;
import meijiequan.model.ChongZhiJiLu;
import meijiequan.model.HuiYuan;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;

@Service
public class HuiYuanService {

    private final HuiYuanDao dao;
    private final XiTongPeiZhiDao peiZhiDao;

    public HuiYuanService(HuiYuanDao dao, XiTongPeiZhiDao peiZhiDao) {
        this.dao = dao;
        this.peiZhiDao = peiZhiDao;
    }

    public Map<String, Object> chaXunList(String guanJianZi, String dengJi,
                                          Integer menDianId, String zhuangTai,
                                          int ye, int daXiao) {
        String kw = ShuJuGongJu.kongBuShiKong(guanJianZi);
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<Map<String, Object>> rows = dao.chaXunList(kw, dengJi, menDianId, zhuangTai,
                ye, daXiao);
        long zongShu = dao.chaXunZongShu(kw, dengJi, menDianId, zhuangTai);
        return TongYongHuanZhuang.fenYe(rows, zongShu, ye, daXiao);
    }

    public List<Map<String, Object>> chaXunQuanBu(String zhuangTai) {
        return dao.chaXunQuanBu(zhuangTai);
    }

    public HuiYuan chaXunById(int id) {
        return dao.chaXunById(id);
    }

    @Transactional
    public Map<String, Object> tianJia(HuiYuan h) {
        String cuo = jiaoYan(h);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        h.setXingMing(h.getXingMing().trim());
        if (dao.dianHuaCunZai(h.getDianHua(), 0)) {
            return TongYongHuanZhuang.shiBai("这个手机号已经开过卡了");
        }
        h.setKaHao(shengChengKaHao());
        if (h.getDengJi() == null) {
            h.setDengJi("普通");
        }
        if (h.getZhuangTai() == null || h.getZhuangTai().trim().isEmpty()) {
            h.setZhuangTai("正常");
        }
        h.setYuE(BigDecimal.ZERO);
        h.setLeiJiChongZhi(BigDecimal.ZERO);
        h.setLeiJiXiaoFei(BigDecimal.ZERO);
        dao.tianJia(h);
        return TongYongHuanZhuang.chengGong("卡开好了，卡号 " + h.getKaHao());
    }

    @Transactional
    public Map<String, Object> xiuGai(HuiYuan h) {
        if (h.getId() == null) {
            return TongYongHuanZhuang.shiBai("没找到要改的会员");
        }
        HuiYuan lao = dao.chaXunById(h.getId());
        if (lao == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        String cuo = jiaoYan(h);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        h.setXingMing(h.getXingMing().trim());
        if (dao.dianHuaCunZai(h.getDianHua(), h.getId())) {
            return TongYongHuanZhuang.shiBai("这个手机号已经开过卡了");
        }
        dao.xiuGai(h);
        return TongYongHuanZhuang.chengGong("改好了");
    }

    @Transactional
    public Map<String, Object> shanChu(int id) {
        HuiYuan h = dao.chaXunById(id);
        if (h == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        if (h.getYuE() != null && h.getYuE().doubleValue() > 0) {
            return TongYongHuanZhuang.shiBai(
                    "卡里还剩 " + h.getYuE() + " 元，删不掉，冻结掉就行");
        }
        long gongDanShu = dao.chaXunGongDanShu(id);
        if (gongDanShu > 0) {
            return TongYongHuanZhuang.shiBai(
                    "这位会员还有 " + gongDanShu + " 笔工单，不能删，冻结掉就行");
        }
        dao.shanChu(id);
        return TongYongHuanZhuang.chengGong("删掉了");
    }

    @Transactional
    public Map<String, Object> dongJie(int id, String zhuangTai) {
        HuiYuan h = dao.chaXunById(id);
        if (h == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        if ("冻结".equals(zhuangTai) && h.getYuE().doubleValue() > 0) {
            return TongYongHuanZhuang.shiBai(
                    "卡里还有 " + h.getYuE() + " 元，冻结之前得先把余额清掉");
        }
        h.setZhuangTai(zhuangTai);
        dao.xiuGai(h);
        return TongYongHuanZhuang.chengGong("状态改成" + zhuangTai + "了");
    }

    @Transactional
    public Map<String, Object> chongZhi(ChongZhiDan dan) {
        if (dan.getHuiYuanId() == null) {
            return TongYongHuanZhuang.shiBai("没选会员");
        }
        HuiYuan h = dao.chaXunById(dan.getHuiYuanId());
        if (h == null) {
            return TongYongHuanZhuang.shiBai("这个会员不存在了");
        }
        if ("冻结".equals(h.getZhuangTai())) {
            return TongYongHuanZhuang.shiBai("这张卡已经冻结了，先解冻再充");
        }
        if (dan.getJinE() == null || dan.getJinE().doubleValue() < 1
                || dan.getJinE().doubleValue() > 50000) {
            return TongYongHuanZhuang.shiBai("充值金额填1到50000之间");
        }
        // 最低充值金额从配置里读
        String zuiDiStr = peiZhiDao.chaXianPeiZhiZhi("chong_zhi_zui_di");
        double zuiDi = 500;
        if (zuiDiStr != null) {
            try {
                zuiDi = Double.parseDouble(zuiDiStr);
            } catch (Exception e) {
                zuiDi = 500;
            }
        }
        if (dan.getJinE().doubleValue() < zuiDi) {
            return TongYongHuanZhuang.shiBai("低于门店规定的最低充值金额 " + zuiDi + " 元");
        }
        BigDecimal zengSong = dan.getZengSongJinE();
        if (zengSong == null) {
            zengSong = jiSuanZengSong(h.getDengJi(), dan.getJinE());
        }
        if (zengSong.doubleValue() < 0) {
            return TongYongHuanZhuang.shiBai("赠送金额不能为负");
        }
        if (zengSong.doubleValue() > dan.getJinE().doubleValue()) {
            return TongYongHuanZhuang.shiBai("赠送金额比充值金额还大，不太对吧");
        }
        BigDecimal jinE = dan.getJinE().setScale(2, RoundingMode.HALF_UP);
        BigDecimal song = zengSong.setScale(2, RoundingMode.HALF_UP);

        ChongZhiJiLu jiLu = new ChongZhiJiLu();
        jiLu.setHuiYuanId(h.getId());
        jiLu.setChongZhiJinE(jinE);
        jiLu.setZengSongJinE(song);
        jiLu.setZhiFuFangShi(dan.getZhiFuFangShi() == null ? "现金" : dan.getZhiFuFangShi());
        jiLu.setCaoZuoRen(dan.getCaoZuoRen());
        dao.tianJiaChongZhiJiLu(jiLu);

        dao.gengXinYuE(h.getId(), h.getYuE().add(jinE).add(song));
        dao.zengJiaLeiJiChongZhi(h.getId(), jinE);
        return TongYongHuanZhuang.chengGong(
                "充好了，到账 " + jinE.add(song) + " 元", h.getYuE().add(jinE).add(song));
    }

    // 等级对应的赠送比例
    public BigDecimal jiSuanZengSong(String dengJi, BigDecimal jinE) {
        double lv = 0;
        if ("银卡".equals(dengJi)) {
            lv = 0.03;
        } else if ("金卡".equals(dengJi)) {
            lv = 0.05;
        } else if ("黑金".equals(dengJi)) {
            lv = 0.08;
        }
        return jinE.multiply(new BigDecimal(String.valueOf(lv)))
                .setScale(2, RoundingMode.HALF_UP);
    }

    public Map<String, Object> chaXunChongZhiJiLu(int huiYuanId, int ye, int daXiao) {
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<ChongZhiJiLu> list = dao.chaXunChongZhiJiLu(huiYuanId, ye, daXiao);
        long zongShu = dao.chaXunChongZhiZongShu(huiYuanId);
        return TongYongHuanZhuang.fenYe(list, zongShu, ye, daXiao);
    }

    public List<?> chaXunXiaoFeiLiuShui(int huiYuanId) {
        return dao.chaXunXiaoFeiLiuShui(huiYuanId);
    }

    private String jiaoYan(HuiYuan h) {
        if (h.getXingMing() == null || h.getXingMing().trim().isEmpty()) {
            return "会员姓名不能为空";
        }
        if (h.getDianHua() == null || !h.getDianHua().matches("^1[3-9]\\d{9}$")) {
            return "手机号格式不对，11位开头1";
        }
        if (h.getMenDianId() == null) {
            return "得先选开卡门店";
        }
        if (h.getDengJi() == null) {
            return "会员等级不能为空";
        }
        return null;
    }

    // 卡号 MJQ + 6位数字
    private String shengChengKaHao() {
        String qian = peiZhiDao.chaXianPeiZhiZhi("hui_yuan_ka_qian_zhui");
        if (qian == null || qian.trim().isEmpty()) {
            qian = "MJQ";
        }
        for (int i = 0; i < 20; i++) {
            int num = 100000 + (int) (Math.random() * 900000);
            String hao = qian + num;
            if (!dao.kaHaoCunZai(hao)) {
                return hao;
            }
        }
        return qian + System.currentTimeMillis() % 1000000;
    }

    public String chaXunMoRenKaiKaRiQi() {
        return LocalDate.now().toString();
    }
}
