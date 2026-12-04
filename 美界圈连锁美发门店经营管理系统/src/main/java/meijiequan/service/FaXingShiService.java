package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.FaXingShiDao;
import meijiequan.model.FaXingShi;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class FaXingShiService {

    private final FaXingShiDao dao;

    public FaXingShiService(FaXingShiDao dao) {
        this.dao = dao;
    }

    // 职级对应的默认提成，界面上选完职级能带出比例
    public static BigDecimal moRenTiCheng(String zhiJi) {
        if ("初级".equals(zhiJi)) {
            return new BigDecimal("8.00");
        }
        if ("中级".equals(zhiJi)) {
            return new BigDecimal("12.00");
        }
        if ("高级".equals(zhiJi)) {
            return new BigDecimal("15.00");
        }
        if ("总监".equals(zhiJi)) {
            return new BigDecimal("20.00");
        }
        return new BigDecimal("10.00");
    }

    public Map<String, Object> chaXunList(String guanJianZi, Integer menDianId,
                                          String zhiJi, String zhuangTai,
                                          int ye, int daXiao) {
        String kw = ShuJuGongJu.kongBuShiKong(guanJianZi);
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<Map<String, Object>> rows = dao.chaXunList(kw, menDianId, zhiJi, zhuangTai,
                ye, daXiao);
        long zongShu = dao.chaXunZongShu(kw, menDianId, zhiJi, zhuangTai);
        return TongYongHuanZhuang.fenYe(rows, zongShu, ye, daXiao);
    }

    public List<Map<String, Object>> chaXunQuanBu(Integer menDianId, String zhuangTai) {
        return dao.chaXunQuanBu(menDianId, zhuangTai);
    }

    public FaXingShi chaXunById(int id) {
        return dao.chaXunById(id);
    }

    public BigDecimal chaXunMoRenTiCheng(String zhiJi) {
        return moRenTiCheng(zhiJi);
    }

    @Transactional
    public Map<String, Object> tianJia(FaXingShi x) {
        if (x.getGongHao() == null || x.getGongHao().trim().isEmpty()) {
            return TongYongHuanZhuang.shiBai("工号不能为空");
        }
        if (x.getXingMing() == null || x.getXingMing().trim().isEmpty()) {
            return TongYongHuanZhuang.shiBai("姓名不能为空");
        }
        if (x.getDianHua() == null || !x.getDianHua().matches("^1[3-9]\\d{9}$")) {
            return TongYongHuanZhuang.shiBai("手机号格式不对，11位开头1");
        }
        if (x.getMenDianId() == null) {
            return TongYongHuanZhuang.shiBai("得先选所属门店");
        }
        if (x.getZhiJi() == null || x.getZhiJi().trim().isEmpty()) {
            return TongYongHuanZhuang.shiBai("职级不能为空");
        }
        if (x.getTiCheng() == null || x.getTiCheng().doubleValue() < 0
                || x.getTiCheng().doubleValue() > 100) {
            return TongYongHuanZhuang.shiBai("提成比例要在0到100之间");
        }
        x.setGongHao(x.getGongHao().trim());
        x.setXingMing(x.getXingMing().trim());
        if (dao.gongHaoCunZai(x.getGongHao(), 0)) {
            return TongYongHuanZhuang.shiBai("工号 " + x.getGongHao() + " 已经有人用了");
        }
        if (dao.dianHuaCunZai(x.getDianHua(), 0)) {
            return TongYongHuanZhuang.shiBai("这个手机号已经被别的发型师占用了");
        }
        if (x.getZhuangTai() == null || x.getZhuangTai().trim().isEmpty()) {
            x.setZhuangTai("在职");
        }
        dao.tianJia(x);
        return TongYongHuanZhuang.chengGong("发型师加好了");
    }

    @Transactional
    public Map<String, Object> xiuGai(FaXingShi x) {
        if (x.getId() == null) {
            return TongYongHuanZhuang.shiBai("没找到要改的发型师");
        }
        FaXingShi lao = dao.chaXunById(x.getId());
        if (lao == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        if (x.getGongHao() == null || x.getGongHao().trim().isEmpty()) {
            return TongYongHuanZhuang.shiBai("工号不能为空");
        }
        if (x.getXingMing() == null || x.getXingMing().trim().isEmpty()) {
            return TongYongHuanZhuang.shiBai("姓名不能为空");
        }
        if (x.getDianHua() == null || !x.getDianHua().matches("^1[3-9]\\d{9}$")) {
            return TongYongHuanZhuang.shiBai("手机号格式不对，11位开头1");
        }
        if (x.getTiCheng() == null || x.getTiCheng().doubleValue() < 0
                || x.getTiCheng().doubleValue() > 100) {
            return TongYongHuanZhuang.shiBai("提成比例要在0到100之间");
        }
        x.setGongHao(x.getGongHao().trim());
        x.setXingMing(x.getXingMing().trim());
        if (dao.gongHaoCunZai(x.getGongHao(), x.getId())) {
            return TongYongHuanZhuang.shiBai("工号 " + x.getGongHao() + " 已经有人用了");
        }
        if (dao.dianHuaCunZai(x.getDianHua(), x.getId())) {
            return TongYongHuanZhuang.shiBai("这个手机号已经被别的发型师占用了");
        }
        dao.xiuGai(x);
        return TongYongHuanZhuang.chengGong("改好了");
    }

    @Transactional
    public Map<String, Object> shanChu(int id) {
        FaXingShi x = dao.chaXunById(id);
        if (x == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        long yuYueShu = dao.chaXianWeiWanChengYuYue(id);
        if (yuYueShu > 0) {
            return TongYongHuanZhuang.shiBai(
                    "这位发型师还有 " + yuYueShu + " 个没结束的预约，改成离职比较合适");
        }
        long gongDanShu = dao.chaXianWeiWanChengGongDan(id);
        if (gongDanShu > 0) {
            return TongYongHuanZhuang.shiBai(
                    "这位发型师还有 " + gongDanShu + " 笔已收款工单，不能删");
        }
        dao.shanChu(id);
        return TongYongHuanZhuang.chengGong("删掉了");
    }

    public Map<String, Object> tongJi() {
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("zongShu", dao.tongJi());
        return map;
    }
}
