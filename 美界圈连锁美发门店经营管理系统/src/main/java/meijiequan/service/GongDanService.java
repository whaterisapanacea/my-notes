package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.GongDanDao;
import meijiequan.model.GongDan;
import meijiequan.model.PingJiaDan;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

@Service
public class GongDanService {

    private final GongDanDao dao;

    public GongDanService(GongDanDao dao) {
        this.dao = dao;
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
        List<Map<String, Object>> rows = dao.chaXunList(kaiShi, jieShu, menDianId,
                faXingShiId, zhiFuFangShi, zhuangTai, guanJianZi, ye, daXiao);
        long zongShu = dao.chaXunZongShu(kaiShi, jieShu, menDianId, faXingShiId,
                zhiFuFangShi, zhuangTai, guanJianZi);
        return TongYongHuanZhuang.fenYe(rows, zongShu, ye, daXiao);
    }

    public Map<String, Object> chaXunDetail(int id) {
        GongDan g = dao.chaXunById(id);
        if (g == null) {
            return TongYongHuanZhuang.shiBai("这张单子不存在");
        }
        Map<String, Object> map = TongYongHuanZhuang.chengGong("查到了");
        map.put("gongDan", g);
        map.put("xiangMuMingXi", dao.chaXunXiangMuMingXi(id));
        map.put("haoCaiMingXi", dao.chaXunHaoCaiMingXi(id));
        return map;
    }

    @Transactional
    public Map<String, Object> pingJia(PingJiaDan dan) {
        if (dan == null || dan.getGongDanId() == null) {
            return TongYongHuanZhuang.shiBai("没找到要评价的工单");
        }
        GongDan g = dao.chaXunById(dan.getGongDanId());
        if (g == null) {
            return TongYongHuanZhuang.shiBai("这张单子不存在");
        }
        if ("已退单".equals(g.getZhuangTai())) {
            return TongYongHuanZhuang.shiBai("已经退单的工单不能评价");
        }
        if (dan.getPingFen() == null || dan.getPingFen() < 1 || dan.getPingFen() > 5) {
            return TongYongHuanZhuang.shiBai("评分打1到5星");
        }
        String pingJia = dan.getPingJia();
        if (pingJia != null && pingJia.length() > 300) {
            return TongYongHuanZhuang.shiBai("评价最多写300个字");
        }
        dao.sheZhiPingJia(dan.getGongDanId(), dan.getPingFen(), pingJia);
        return TongYongHuanZhuang.chengGong("评价记下了，谢谢顾客反馈");
    }
}
