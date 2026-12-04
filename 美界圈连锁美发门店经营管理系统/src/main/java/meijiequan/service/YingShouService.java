package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.YingShouDao;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class YingShouService {

    private final YingShouDao dao;

    public YingShouService(YingShouDao dao) {
        this.dao = dao;
    }

    // 默认查最近30天
    private String[] fanWei(String kaiShi, String jieShu) {
        LocalDate jie = LocalDate.now();
        LocalDate kai = jie.minusDays(29);
        if (kaiShi != null && !kaiShi.trim().isEmpty()) {
            kai = LocalDate.parse(kaiShi.trim());
        }
        if (jieShu != null && !jieShu.trim().isEmpty()) {
            jie = LocalDate.parse(jieShu.trim());
        }
        String[] fanWei = new String[2];
        fanWei[0] = kai + " 00:00:00";
        fanWei[1] = jie + " 23:59:59";
        return fanWei;
    }

    public Map<String, Object> chaXunZongHe(String kaiShi, String jieShu, Integer menDianId) {
        String[] fw = fanWei(kaiShi, jieShu);
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("kaiShi", fw[0]);
        map.put("jieShu", fw[1]);
        map.put("zongHe", dao.chaXunZongHe(fw[0], fw[1], menDianId));
        return map;
    }

    public List<Map<String, Object>> chaXunMenDian(String kaiShi, String jieShu,
                                                  Integer menDianId) {
        String[] fw = fanWei(kaiShi, jieShu);
        return dao.chaXunMenDian(fw[0], fw[1], menDianId);
    }

    public List<Map<String, Object>> chaXunXiangMu(String kaiShi, String jieShu,
                                                  Integer menDianId) {
        String[] fw = fanWei(kaiShi, jieShu);
        List<Map<String, Object>> list = dao.chaXunXiangMu(fw[0], fw[1], menDianId);
        // 顺便算一下各分类占比，前端直接用
        double zong = 0;
        for (int i = 0; i < list.size(); i++) {
            Object v = list.get(i).get("jinEHeJi");
            if (v != null) {
                zong = zong + new java.math.BigDecimal(String.valueOf(v)).doubleValue();
            }
        }
        for (int i = 0; i < list.size(); i++) {
            Object v = list.get(i).get("jinEHeJi");
            double dan = v == null ? 0
                    : new java.math.BigDecimal(String.valueOf(v)).doubleValue();
            double bai = zong <= 0 ? 0 : Math.round(dan / zong * 10000) / 100.0;
            list.get(i).put("zhanBi", bai);
        }
        return list;
    }

    public List<Map<String, Object>> chaXunFaXingShi(String kaiShi, String jieShu,
                                                     Integer menDianId) {
        String[] fw = fanWei(kaiShi, jieShu);
        return dao.chaXunFaXingShi(fw[0], fw[1], menDianId);
    }

    public List<Map<String, Object>> chaXunQuZhou(String kaiShi, String jieShu,
                                                 Integer menDianId) {
        String[] fw = fanWei(kaiShi, jieShu);
        return dao.chaXunQuZhou(fw[0], fw[1], menDianId);
    }

    public List<Map<String, Object>> chaXunZhiFuFangShi(String kaiShi, String jieShu,
                                                        Integer menDianId) {
        String[] fw = fanWei(kaiShi, jieShu);
        return dao.chaXunZhiFuFangShi(fw[0], fw[1], menDianId);
    }

    // 首页用的一行汇总
    public Map<String, Object> chaXunZhanShi() {
        Map<String, Object> map = dao.chaXunZongHe(null, null, null);
        return map;
    }
}
