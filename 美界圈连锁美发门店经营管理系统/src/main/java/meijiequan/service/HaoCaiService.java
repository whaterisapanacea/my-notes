package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.HaoCaiDao;
import meijiequan.model.HaoCai;
import meijiequan.model.HaoCaiLiuShui;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

@Service
public class HaoCaiService {

    private final HaoCaiDao dao;

    public HaoCaiService(HaoCaiDao dao) {
        this.dao = dao;
    }

    public Map<String, Object> chaXunList(String guanJianZi, String fenLei, Integer menDianId,
                                          String zhuangTai, boolean diKuCun,
                                          int ye, int daXiao) {
        String kw = ShuJuGongJu.kongBuShiKong(guanJianZi);
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<Map<String, Object>> rows = dao.chaXunList(kw, fenLei, menDianId, zhuangTai,
                diKuCun, ye, daXiao);
        long zongShu = dao.chaXunZongShu(kw, fenLei, menDianId, zhuangTai, diKuCun);
        return TongYongHuanZhuang.fenYe(rows, zongShu, ye, daXiao);
    }

    public List<Map<String, Object>> chaXunQuanBu(Integer menDianId, String zhuangTai) {
        return dao.chaXunQuanBu(menDianId, zhuangTai);
    }

    public List<String> chaXunFenLei() {
        return dao.chaXunFenLei();
    }

    public HaoCai chaXunById(int id) {
        return dao.chaXunById(id);
    }

    @Transactional
    public Map<String, Object> tianJia(HaoCai h) {
        String cuo = jiaoYan(h);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        h.setHaoCaiBianMa(h.getHaoCaiBianMa().trim());
        h.setMingCheng(h.getMingCheng().trim());
        if (dao.bianMaCunZai(h.getHaoCaiBianMa(), 0)) {
            return TongYongHuanZhuang.shiBai("编码 " + h.getHaoCaiBianMa() + " 已经用过了");
        }
        if (h.getZhuangTai() == null || h.getZhuangTai().trim().isEmpty()) {
            h.setZhuangTai("正常");
        }
        dao.tianJia(h);
        // 建档的时候直接记一笔入库
        if (h.getKuCun() != null && h.getKuCun() > 0) {
            HaoCaiLiuShui ls = new HaoCaiLiuShui();
            ls.setHaoCaiId(h.getId());
            ls.setLeiXing("入库");
            ls.setShuLiang(h.getKuCun());
            ls.setQianKuCun(0);
            ls.setHouKuCun(h.getKuCun());
            ls.setCaoZuoRen("建档");
            dao.tianJiaLiuShui(ls);
        }
        return TongYongHuanZhuang.chengGong("耗材加好了");
    }

    @Transactional
    public Map<String, Object> xiuGai(HaoCai h) {
        if (h.getId() == null) {
            return TongYongHuanZhuang.shiBai("没找到要改的耗材");
        }
        HaoCai lao = dao.chaXunById(h.getId());
        if (lao == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        if (h.getHaoCaiBianMa() == null || h.getHaoCaiBianMa().trim().isEmpty()) {
            return TongYongHuanZhuang.shiBai("编码不能为空");
        }
        if (h.getMingCheng() == null || h.getMingCheng().trim().isEmpty()) {
            return TongYongHuanZhuang.shiBai("名称不能为空");
        }
        if (h.getAnQuanKuCun() == null || h.getAnQuanKuCun() < 0) {
            return TongYongHuanZhuang.shiBai("安全库存不能为负");
        }
        if (h.getJinJia() == null || h.getJinJia().doubleValue() < 0) {
            return TongYongHuanZhuang.shiBai("进价不能为负");
        }
        if (h.getMenDianId() == null) {
            return TongYongHuanZhuang.shiBai("得先选所属门店");
        }
        h.setHaoCaiBianMa(h.getHaoCaiBianMa().trim());
        h.setMingCheng(h.getMingCheng().trim());
        if (dao.bianMaCunZai(h.getHaoCaiBianMa(), h.getId())) {
            return TongYongHuanZhuang.shiBai("编码 " + h.getHaoCaiBianMa() + " 已经用过了");
        }
        dao.xiuGai(h);
        return TongYongHuanZhuang.chengGong("改好了");
    }

    @Transactional
    public Map<String, Object> shanChu(int id) {
        HaoCai h = dao.chaXunById(id);
        if (h == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        long liuShuShu = dao.chaXunLiuShuiShu(id);
        if (liuShuShu > 0) {
            return TongYongHuanZhuang.shiBai(
                    "这种耗材已经有 " + liuShuShu + " 条出入库流水，删不掉，改为停用");
        }
        dao.shanChu(id);
        return TongYongHuanZhuang.chengGong("删掉了");
    }

    @Transactional
    public Map<String, Object> ruKu(int haoCaiId, int shuLiang, String caoZuoRen, String beiZhu) {
        HaoCai h = dao.chaXunById(haoCaiId);
        if (h == null) {
            return TongYongHuanZhuang.shiBai("这种耗材不存在");
        }
        if ("停用".equals(h.getZhuangTai())) {
            return TongYongHuanZhuang.shiBai("这种耗材已经停用了，先启用再入库");
        }
        if (shuLiang <= 0) {
            return TongYongHuanZhuang.shiBai("入库数量要大于0");
        }
        if (shuLiang > 100000) {
            return TongYongHuanZhuang.shiBai("一次入库别超过10万");
        }
        int qian = h.getKuCun();
        int hou = qian + shuLiang;
        dao.gengXinKuCun(haoCaiId, hou);

        HaoCaiLiuShui ls = new HaoCaiLiuShui();
        ls.setHaoCaiId(haoCaiId);
        ls.setLeiXing("入库");
        ls.setShuLiang(shuLiang);
        ls.setQianKuCun(qian);
        ls.setHouKuCun(hou);
        ls.setCaoZuoRen(caoZuoRen);
        dao.tianJiaLiuShui(ls);
        return TongYongHuanZhuang.chengGong(
                "入库 " + shuLiang + " " + h.getDanWei() + "，现在库存 " + hou,
                hou);
    }

    @Transactional
    public Map<String, Object> chuKu(int haoCaiId, int shuLiang, String caoZuoRen,
                                     String beiZhu, String gongDanHao) {
        HaoCai h = dao.chaXunById(haoCaiId);
        if (h == null) {
            return TongYongHuanZhuang.shiBai("这种耗材不存在");
        }
        if ("停用".equals(h.getZhuangTai())) {
            return TongYongHuanZhuang.shiBai("这种耗材已经停用了");
        }
        if (shuLiang <= 0) {
            return TongYongHuanZhuang.shiBai("出库数量要大于0");
        }
        int qian = h.getKuCun();
        if (shuLiang > qian) {
            return TongYongHuanZhuang.shiBai(
                    "库存只剩 " + qian + " " + h.getDanWei() + "，不够出 " + shuLiang);
        }
        int hou = qian - shuLiang;
        dao.gengXinKuCun(haoCaiId, hou);

        HaoCaiLiuShui ls = new HaoCaiLiuShui();
        ls.setHaoCaiId(haoCaiId);
        ls.setLeiXing("出库");
        ls.setShuLiang(shuLiang);
        ls.setQianKuCun(qian);
        ls.setHouKuCun(hou);
        ls.setGuanLianGongDan(gongDanHao);
        ls.setCaoZuoRen(caoZuoRen);
        dao.tianJiaLiuShui(ls);
        return TongYongHuanZhuang.chengGong(
                "出库 " + shuLiang + " " + h.getDanWei() + "，现在库存 " + hou, hou);
    }

    public Map<String, Object> chaXunLiuShui(Integer haoCaiId, int ye, int daXiao) {
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<HaoCaiLiuShui> list = dao.chaXunLiuShui(haoCaiId, ye, daXiao);
        long zongShu = dao.chaXunLiuShuiZongShu(haoCaiId);
        return TongYongHuanZhuang.fenYe(list, zongShu, ye, daXiao);
    }

    private String jiaoYan(HaoCai h) {
        if (h.getHaoCaiBianMa() == null || h.getHaoCaiBianMa().trim().isEmpty()) {
            return "耗材编码不能为空";
        }
        if (h.getMingCheng() == null || h.getMingCheng().trim().isEmpty()) {
            return "耗材名称不能为空";
        }
        if (h.getFenLei() == null || h.getFenLei().trim().isEmpty()) {
            return "分类不能为空";
        }
        if (h.getDanWei() == null || h.getDanWei().trim().isEmpty()) {
            return "单位不能为空";
        }
        if (h.getKuCun() == null || h.getKuCun() < 0) {
            return "库存数量不能为负";
        }
        if (h.getAnQuanKuCun() == null || h.getAnQuanKuCun() < 0) {
            return "安全库存不能为负";
        }
        if (h.getJinJia() == null || h.getJinJia().doubleValue() < 0) {
            return "进价不能为负";
        }
        if (h.getMenDianId() == null) {
            return "得先选所属门店";
        }
        return null;
    }
}
