package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.XiangMuDao;
import meijiequan.model.XiangMu;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

@Service
public class XiangMuService {

    private final XiangMuDao dao;

    public XiangMuService(XiangMuDao dao) {
        this.dao = dao;
    }

    public Map<String, Object> chaXunList(String guanJianZi, String fenLei,
                                          String zhuangTai, int ye, int daXiao) {
        String kw = ShuJuGongJu.kongBuShiKong(guanJianZi);
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<Map<String, Object>> rows = dao.chaXunList(kw, fenLei, zhuangTai, ye, daXiao);
        long zongShu = dao.chaXunZongShu(kw, fenLei, zhuangTai);
        return TongYongHuanZhuang.fenYe(rows, zongShu, ye, daXiao);
    }

    public List<Map<String, Object>> chaXunShangJia() {
        return dao.chaXunShangJia();
    }

    public List<Map<String, Object>> chaXunQuanBu(String zhuangTai) {
        return dao.chaXunQuanBu(zhuangTai);
    }

    public List<String> chaXunFenLei() {
        return dao.chaXunFenLei();
    }

    public XiangMu chaXunById(int id) {
        return dao.chaXunById(id);
    }

    @Transactional
    public Map<String, Object> tianJia(XiangMu x) {
        String cuo = jiaoYan(x, 0);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        x.setXiangMuBianMa(x.getXiangMuBianMa().trim());
        x.setXiangMuMing(x.getXiangMuMing().trim());
        if (dao.bianMaCunZai(x.getXiangMuBianMa(), 0)) {
            return TongYongHuanZhuang.shiBai("编码 " + x.getXiangMuBianMa() + " 已经用过了");
        }
        if (dao.mingChengCunZai(x.getXiangMuMing(), 0)) {
            return TongYongHuanZhuang.shiBai("已经有同名的服务项目了");
        }
        if (x.getZhuangTai() == null || x.getZhuangTai().trim().isEmpty()) {
            x.setZhuangTai("上架");
        }
        dao.tianJia(x);
        return TongYongHuanZhuang.chengGong("项目加好了");
    }

    @Transactional
    public Map<String, Object> xiuGai(XiangMu x) {
        if (x.getId() == null) {
            return TongYongHuanZhuang.shiBai("没找到要改的项目");
        }
        XiangMu lao = dao.chaXunById(x.getId());
        if (lao == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        String cuo = jiaoYan(x, x.getId());
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        x.setXiangMuBianMa(x.getXiangMuBianMa().trim());
        x.setXiangMuMing(x.getXiangMuMing().trim());
        if (dao.bianMaCunZai(x.getXiangMuBianMa(), x.getId())) {
            return TongYongHuanZhuang.shiBai("编码 " + x.getXiangMuBianMa() + " 已经用过了");
        }
        if (dao.mingChengCunZai(x.getXiangMuMing(), x.getId())) {
            return TongYongHuanZhuang.shiBai("已经有同名的服务项目了");
        }
        dao.xiuGai(x);
        return TongYongHuanZhuang.chengGong("改好了");
    }

    @Transactional
    public Map<String, Object> shanChu(int id) {
        XiangMu x = dao.chaXunById(id);
        if (x == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        long yongLiang = dao.chaXunGongDanYongLiang(id);
        if (yongLiang > 0) {
            return TongYongHuanZhuang.shiBai(
                    "这个项目已经在 " + yongLiang + " 笔工单里用过了，删不掉，改为下架吧");
        }
        dao.shanChu(id);
        return TongYongHuanZhuang.chengGong("删掉了");
    }

    @Transactional
    public Map<String, Object> gaiZhuangTai(int id, String zhuangTai) {
        XiangMu x = dao.chaXunById(id);
        if (x == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        if ("上架".equals(zhuangTai) && "下架".equals(x.getZhuangTai())) {
            // 重新上架的时候检查下架期间有没有被删掉同类
            x.setZhuangTai("上架");
            dao.xiuGai(x);
            return TongYongHuanZhuang.chengGong("重新上架了");
        }
        x.setZhuangTai("下架");
        dao.xiuGai(x);
        return TongYongHuanZhuang.chengGong("已经下架");
    }

    private String jiaoYan(XiangMu x, int exceptId) {
        if (x.getXiangMuBianMa() == null || x.getXiangMuBianMa().trim().isEmpty()) {
            return "项目编码不能为空";
        }
        if (x.getXiangMuMing() == null || x.getXiangMuMing().trim().isEmpty()) {
            return "项目名称不能为空";
        }
        if (x.getFenLei() == null || x.getFenLei().trim().isEmpty()) {
            return "分类不能为空";
        }
        if (x.getBiaoZhunJia() == null || x.getBiaoZhunJia().doubleValue() <= 0) {
            return "标准价要大于0";
        }
        if (x.getHuiYuanJia() == null || x.getHuiYuanJia().doubleValue() <= 0) {
            return "会员价要大于0";
        }
        if (x.getHuiYuanJia().doubleValue() > x.getBiaoZhunJia().doubleValue()) {
            return "会员价不能高于标准价";
        }
        if (x.getShiChang() == null || x.getShiChang() < 15 || x.getShiChang() > 480) {
            return "时长填15到480分钟之间";
        }
        if (x.getHaoCaiChengBen() == null || x.getHaoCaiChengBen().doubleValue() < 0) {
            return "耗材成本不能为负";
        }
        return null;
    }
}
