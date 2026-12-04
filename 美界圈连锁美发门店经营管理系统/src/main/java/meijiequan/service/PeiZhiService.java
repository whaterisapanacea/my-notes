package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.XiTongPeiZhiDao;
import meijiequan.model.XiTongPeiZhi;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

@Service
public class PeiZhiService {

    private final XiTongPeiZhiDao dao;

    public PeiZhiService(XiTongPeiZhiDao dao) {
        this.dao = dao;
    }

    // 系统内置的配置键不能删
    private static final String[] NEI_ZHI = {
            "lian_suo_ming_cheng", "ke_fu_dian_hua", "ying_ye_kai_shi", "ying_ye_jie_shu",
            "hui_yuan_ka_qian_zhui", "hui_yuan_zhe_kou", "chong_zhi_zui_di", "zeng_song_gui_ze",
            "shou_yin_mo_ling", "tui_dan_xian_zhi", "da_yin_xiao_piao", "yu_yue_jian_ge",
            "yu_yue_ti_qian", "qu_xiao_xian_zhi", "di_ku_cun_ti_xing", "hao_cai_chu_ku",
            "ti_cheng_jie_suan_ri", "bao_biao_mo_ren_tian_shu", "hui_yuan_sheng_ri_ti_xing",
            "men_dian_gong_wei_shu"
    };

    public Map<String, Object> chaXunList(String fenZu, String guanJianZi,
                                          int ye, int daXiao) {
        String kw = ShuJuGongJu.kongBuShiKong(guanJianZi);
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<Map<String, Object>> rows = dao.chaXunList(fenZu, kw, ye, daXiao);
        long zongShu = dao.chaXunZongShu(fenZu, kw);
        Map<String, Object> map = TongYongHuanZhuang.fenYe(rows, zongShu, ye, daXiao);
        map.put("neiZhiJian", NEI_ZHI);
        return map;
    }

    public List<XiTongPeiZhi> chaXunQuanBu() {
        return dao.chaXunQuanBu();
    }

    public List<String> chaXunFenZu() {
        return dao.chaXunFenZu();
    }

    public XiTongPeiZhi chaXunById(int id) {
        return dao.chaXunById(id);
    }

    public String chaXianPeiZhiZhi(String peiZhiJian) {
        return dao.chaXianPeiZhiZhi(peiZhiJian);
    }

    @Transactional
    public Map<String, Object> tianJia(XiTongPeiZhi p) {
        String cuo = jiaoYan(p);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        p.setPeiZhiJian(p.getPeiZhiJian().trim());
        if (dao.peiZhiJianCunZai(p.getPeiZhiJian(), 0)) {
            return TongYongHuanZhuang.shiBai("配置键 " + p.getPeiZhiJian() + " 已经存在了");
        }
        dao.tianJia(p);
        return TongYongHuanZhuang.chengGong("配置加好了");
    }

    @Transactional
    public Map<String, Object> xiuGai(XiTongPeiZhi p) {
        if (p.getId() == null) {
            return TongYongHuanZhuang.shiBai("没找到要改的配置");
        }
        XiTongPeiZhi lao = dao.chaXunById(p.getId());
        if (lao == null) {
            return TongYongHuanZhuang.shiBai("这条配置已经不在了");
        }
        String cuo = jiaoYan(p);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        // 值改了，键不让改，改了别的模块就读不到了
        dao.xiuGai(p);
        return TongYongHuanZhuang.chengGong("改好了");
    }

    @Transactional
    public Map<String, Object> shanChu(int id) {
        XiTongPeiZhi p = dao.chaXunById(id);
        if (p == null) {
            return TongYongHuanZhuang.shiBai("这条配置已经不在了");
        }
        for (int i = 0; i < NEI_ZHI.length; i++) {
            if (NEI_ZHI[i].equals(p.getPeiZhiJian())) {
                return TongYongHuanZhuang.shiBai(
                        p.getPeiZhiMing() + " 是系统内置配置，不能删，值可以改");
            }
        }
        dao.shanChu(id);
        return TongYongHuanZhuang.chengGong("删掉了");
    }

    private String jiaoYan(XiTongPeiZhi p) {
        if (p.getPeiZhiJian() == null || p.getPeiZhiJian().trim().isEmpty()) {
            return "配置键不能为空";
        }
        String jian = p.getPeiZhiJian().trim();
        if (!jian.matches("^[a-z][a-z0-9_]*$")) {
            return "配置键只能是小写字母、数字和下划线，开头得是字母";
        }
        if (p.getPeiZhiMing() == null || p.getPeiZhiMing().trim().isEmpty()) {
            return "配置名称不能为空";
        }
        if (p.getPeiZhiZhi() == null || p.getPeiZhiZhi().trim().isEmpty()) {
            return "配置值不能为空";
        }
        if (p.getFenZu() == null || p.getFenZu().trim().isEmpty()) {
            return "分组不能为空";
        }
        // 数值类的配置得检查范围，不然别的模块会算错
        String zhi = p.getPeiZhiZhi().trim();
        if ("yu_yue_jian_ge".equals(jian)) {
            double v = shuZhi(zhi, -1);
            if (v < 15 || v > 120) {
                return "预约间隔填15到120分钟";
            }
        }
        if ("hui_yuan_zhe_kou".equals(jian)) {
            double v = shuZhi(zhi, -1);
            if (v < 0.5 || v > 1) {
                return "会员折扣系数填0.5到1";
            }
        }
        if ("chong_zhi_zui_di".equals(jian)) {
            double v = shuZhi(zhi, -1);
            if (v < 1 || v > 1000) {
                return "最低充值金额填1到1000元";
            }
        }
        if ("bao_biao_mo_ren_tian_shu".equals(jian)) {
            double v = shuZhi(zhi, -1);
            if (v < 1 || v > 365) {
                return "报表默认天数填1到365";
            }
        }
        if ("tui_dan_xian_zhi".equals(jian)) {
            double v = shuZhi(zhi, -1);
            if (v < 0 || v > 365) {
                return "退单时限填0到365天";
            }
        }
        if ("men_dian_gong_wei_shu".equals(jian)) {
            double v = shuZhi(zhi, -1);
            if (v < 1 || v > 100) {
                return "默认工位数填1到100";
            }
        }
        return null;
    }

    private double shuZhi(String s, double moRen) {
        try {
            return Double.parseDouble(s);
        } catch (Exception e) {
            return moRen;
        }
    }
}
