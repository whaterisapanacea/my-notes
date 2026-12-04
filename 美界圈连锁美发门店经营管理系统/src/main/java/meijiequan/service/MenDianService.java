package meijiequan.service;

import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.MenDianDao;
import meijiequan.model.MenDian;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

@Service
public class MenDianService {

    private final MenDianDao dao;

    public MenDianService(MenDianDao dao) {
        this.dao = dao;
    }

    public List<MenDian> chaXunQuanBu() {
        return dao.chaXunQuanBu();
    }

    public List<MenDian> chaXunJingYingZhong() {
        return dao.chaXunJingYingZhong();
    }

    public MenDian chaXunById(int id) {
        return dao.chaXunById(id);
    }

    @Transactional
    public Map<String, Object> tianJia(MenDian m) {
        String cuo = jiaoYan(m);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        m.setMenDianMing(m.getMenDianMing().trim());
        if (dao.mingChengCunZai(m.getMenDianMing(), 0)) {
            return TongYongHuanZhuang.shiBai("已经有同名门店了");
        }
        if (m.getZhuangTai() == null || m.getZhuangTai().trim().isEmpty()) {
            m.setZhuangTai("营业中");
        }
        dao.tianJia(m);
        return TongYongHuanZhuang.chengGong("门店加好了");
    }

    @Transactional
    public Map<String, Object> xiuGai(MenDian m) {
        if (m.getId() == null) {
            return TongYongHuanZhuang.shiBai("没找到要改的门店");
        }
        MenDian lao = dao.chaXunById(m.getId());
        if (lao == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        String cuo = jiaoYan(m);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        m.setMenDianMing(m.getMenDianMing().trim());
        if (dao.mingChengCunZai(m.getMenDianMing(), m.getId())) {
            return TongYongHuanZhuang.shiBai("已经有同名门店了");
        }
        dao.xiuGai(m);
        return TongYongHuanZhuang.chengGong("改好了");
    }

    @Transactional
    public Map<String, Object> shanChu(int id) {
        MenDian m = dao.chaXunById(id);
        if (m == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        long fxs = dao.chaXunFaXingShiShu(id);
        long hy = dao.chaXunHuiYuanShu(id);
        long gd = dao.chaXunGongDanShu(id);
        if (fxs > 0 || hy > 0 || gd > 0) {
            StringBuilder msg = new StringBuilder("这家店下面还有数据（");
            if (fxs > 0) {
                msg.append("发型师").append(fxs).append("人 ");
            }
            if (hy > 0) {
                msg.append("会员").append(hy).append("人 ");
            }
            if (gd > 0) {
                msg.append("工单").append(gd).append("笔 ");
            }
            msg.append("），删不掉，改为停业就行");
            return TongYongHuanZhuang.shiBai(msg.toString());
        }
        dao.shanChu(id);
        return TongYongHuanZhuang.chengGong("删掉了");
    }

    @Transactional
    public Map<String, Object> gaiZhuangTai(int id, String zhuangTai) {
        MenDian m = dao.chaXunById(id);
        if (m == null) {
            return TongYongHuanZhuang.shiBai("这条记录已经不在了");
        }
        m.setZhuangTai(zhuangTai);
        dao.xiuGai(m);
        return TongYongHuanZhuang.chengGong("状态改成" + zhuangTai + "了");
    }

    private String jiaoYan(MenDian m) {
        if (m.getMenDianMing() == null || m.getMenDianMing().trim().isEmpty()) {
            return "门店名称不能为空";
        }
        if (m.getGongWeiShu() == null || m.getGongWeiShu() < 1 || m.getGongWeiShu() > 100) {
            return "工位数填1到100之间";
        }
        if (m.getDianHua() != null && !m.getDianHua().trim().isEmpty()
                && !m.getDianHua().matches("^[0-9\\-]{7,20}$")) {
            return "门店电话格式不对";
        }
        return null;
    }
}
