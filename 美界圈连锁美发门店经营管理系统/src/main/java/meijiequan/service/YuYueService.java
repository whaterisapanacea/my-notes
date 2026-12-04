package meijiequan.service;

import meijiequan.common.ShuJuGongJu;
import meijiequan.common.TongYongHuanZhuang;
import meijiequan.dao.MenDianDao;
import meijiequan.dao.YuYueDao;
import meijiequan.model.YuYue;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Map;

@Service
public class YuYueService {

    private final YuYueDao dao;
    private final MenDianDao menDianDao;

    public YuYueService(YuYueDao dao, MenDianDao menDianDao) {
        this.dao = dao;
        this.menDianDao = menDianDao;
    }

    public Map<String, Object> chaXunList(String kaiShi, String jieShu, Integer menDianId,
                                          Integer faXingShiId, String zhuangTai,
                                          String guanJianZi, int ye, int daXiao) {
        if (ye < 1) {
            ye = 1;
        }
        if (daXiao < 1 || daXiao > 200) {
            daXiao = 10;
        }
        List<Map<String, Object>> rows = dao.chaXunList(kaiShi, jieShu, menDianId, faXingShiId,
                zhuangTai, guanJianZi, ye, daXiao);
        long zongShu = dao.chaXunZongShu(kaiShi, jieShu, menDianId, faXingShiId,
                zhuangTai, guanJianZi);
        return TongYongHuanZhuang.fenYe(rows, zongShu, ye, daXiao);
    }

    public YuYue chaXunById(int id) {
        return dao.chaXunById(id);
    }

    @Transactional
    public Map<String, Object> tianJia(YuYue y) {
        String cuo = jiaoYan(y, 0);
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        y.setYuYueHao(shengChengYuYueHao());
        if (y.getZhuangTai() == null || y.getZhuangTai().trim().isEmpty()) {
            y.setZhuangTai("待确认");
        }
        dao.tianJia(y);
        return TongYongHuanZhuang.chengGong("预约加好了，预约号 " + y.getYuYueHao());
    }

    @Transactional
    public Map<String, Object> xiuGai(YuYue y) {
        if (y.getId() == null) {
            return TongYongHuanZhuang.shiBai("没找到要改的预约");
        }
        YuYue lao = dao.chaXunById(y.getId());
        if (lao == null) {
            return TongYongHuanZhuang.shiBai("这条预约已经不在了");
        }
        if ("已完成".equals(lao.getZhuangTai())) {
            return TongYongHuanZhuang.shiBai("已经完成的预约不能再改了");
        }
        String cuo = jiaoYan(y, y.getId());
        if (cuo != null) {
            return TongYongHuanZhuang.shiBai(cuo);
        }
        dao.xiuGai(y);
        return TongYongHuanZhuang.chengGong("改好了");
    }

    @Transactional
    public Map<String, Object> shanChu(int id) {
        YuYue y = dao.chaXunById(id);
        if (y == null) {
            return TongYongHuanZhuang.shiBai("这条预约已经不在了");
        }
        if ("已完成".equals(y.getZhuangTai()) || "已到店".equals(y.getZhuangTai())) {
            return TongYongHuanZhuang.shiBai(
                    "顾客已经到店了，这条预约不能删，取消掉就行");
        }
        dao.shanChu(id);
        return TongYongHuanZhuang.chengGong("删掉了");
    }

    @Transactional
    public Map<String, Object> gaiZhuangTai(int id, String zhuangTai) {
        YuYue y = dao.chaXunById(id);
        if (y == null) {
            return TongYongHuanZhuang.shiBai("这条预约已经不在了");
        }
        String lao = y.getZhuangTai();
        if (!keYiLiuZhuan(lao, zhuangTai)) {
            return TongYongHuanZhuang.shiBai(
                    "状态不能从" + lao + "改成" + zhuangTai);
        }
        dao.gaiZhuangTai(id, zhuangTai);
        return TongYongHuanZhuang.chengGong("状态改成" + zhuangTai + "了");
    }

    // 状态只能一步步往后走，或者直接取消
    private boolean keYiLiuZhuan(String lao, String xin) {
        if ("已取消".equals(xin)) {
            return !"已完成".equals(lao);
        }
        if ("待确认".equals(lao) && "已确认".equals(xin)) {
            return true;
        }
        if ("已确认".equals(lao) && "已到店".equals(xin)) {
            return true;
        }
        if ("已到店".equals(lao) && "已完成".equals(xin)) {
            return true;
        }
        return false;
    }

    // 预约号 YY+yyyyMMdd+4位序号
    private String shengChengYuYueHao() {
        DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyMMdd");
        String tou = "YY" + LocalDateTime.now().format(fmt);
        int xu = dao.chaXunDangTianXuHao(tou) + 1;
        String hou = String.format("%04d", xu);
        String hao = tou + hou;
        int fu = 0;
        while (dao.yuYueHaoCunZai(hao) && fu < 100) {
            xu = xu + 1;
            hao = tou + String.format("%04d", xu);
            fu = fu + 1;
        }
        return hao;
    }

    private String jiaoYan(YuYue y, int exceptId) {
        if (y.getGuKeXingMing() == null || y.getGuKeXingMing().trim().isEmpty()) {
            return "顾客姓名不能为空";
        }
        if (y.getGuKeDianHua() == null || y.getGuKeDianHua().trim().isEmpty()) {
            return "顾客手机号不能为空";
        }
        if (!y.getGuKeDianHua().matches("^1[3-9]\\d{9}$")) {
            return "顾客手机号格式不对";
        }
        if (y.getMenDianId() == null) {
            return "得先选预约的门店";
        }
        if (y.getFaXingShiId() == null) {
            return "得先指定发型师";
        }
        if (y.getYuYueShiJian() == null) {
            return "预约时间不能为空";
        }
        if (y.getYuYueShiJian().isBefore(LocalDateTime.now().minusMinutes(1))) {
            return "预约时间不能早于现在";
        }
        if (y.getYuJiShiChang() == null || y.getYuJiShiChang() < 15
                || y.getYuJiShiChang() > 480) {
            return "预计时长填15到480分钟之间";
        }
        if (y.getGongWeiHao() == null || y.getGongWeiHao().trim().isEmpty()) {
            return "工位号不能为空";
        }
        // 工位号不能超过门店配置的工位数
        int gongWeiShu = menDianDao.chaXunGongWeiShu(y.getMenDianId());
        if (gongWeiShu > 0) {
            int hao = 0;
            try {
                hao = Integer.parseInt(y.getGongWeiHao().replaceAll("[^0-9]", ""));
            } catch (Exception e) {
                hao = 0;
            }
            if (hao > gongWeiShu) {
                return "这个门店只有 " + gongWeiShu + " 个工位，工位号填 " + gongWeiShu + " 以内";
            }
        }
        // 同一发型师时间不能撞
        LocalDateTime kaiShi = y.getYuYueShiJian();
        LocalDateTime jieShu = y.getYuYueShiJian().plusMinutes(y.getYuJiShiChang());
        List<Map<String, Object>> piFan = dao.chaXunPiFanYuYue(y.getMenDianId(),
                y.getFaXingShiId(), kaiShi.minusMinutes(30), jieShu.plusMinutes(30), exceptId);
        if (!piFan.isEmpty()) {
            Map<String, Object> q = piFan.get(0);
            return "这位发型师 " + q.get("yuYueShiJian") + " 已经排了 "
                    + q.get("yuYueHao") + "，时间撞了";
        }
        List<Map<String, Object>> gongWei = dao.chaXunGongWeiYongYuYue(y.getMenDianId(),
                y.getGongWeiHao(), kaiShi.minusMinutes(30), jieShu.plusMinutes(30), exceptId);
        if (!gongWei.isEmpty()) {
            Map<String, Object> q = gongWei.get(0);
            return "工位 " + y.getGongWeiHao() + " 这个时段已经排了 " + q.get("yuYueHao");
        }
        return null;
    }
}
