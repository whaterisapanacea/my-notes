package meijiequan.model;

import java.math.BigDecimal;
import java.util.List;

public class KaiDanDan {

    private Integer huiYuanId;
    private String guKeXingMing;
    private Integer menDianId;
    private Integer faXingShiId;
    private BigDecimal zheKou;
    private BigDecimal shiShou;
    private String zhiFuFangShi;
    private String beiZhu;
    private List<KaiDanXiangMuMingXi> xiangMuMingXi;
    private List<KaiDanHaoCaiMingXi> haoCaiMingXi;

    public Integer getHuiYuanId() {
        return huiYuanId;
    }

    public void setHuiYuanId(Integer huiYuanId) {
        this.huiYuanId = huiYuanId;
    }

    public String getGuKeXingMing() {
        return guKeXingMing;
    }

    public void setGuKeXingMing(String guKeXingMing) {
        this.guKeXingMing = guKeXingMing;
    }

    public Integer getMenDianId() {
        return menDianId;
    }

    public void setMenDianId(Integer menDianId) {
        this.menDianId = menDianId;
    }

    public Integer getFaXingShiId() {
        return faXingShiId;
    }

    public void setFaXingShiId(Integer faXingShiId) {
        this.faXingShiId = faXingShiId;
    }

    public BigDecimal getZheKou() {
        return zheKou;
    }

    public void setZheKou(BigDecimal zheKou) {
        this.zheKou = zheKou;
    }

    public BigDecimal getShiShou() {
        return shiShou;
    }

    public void setShiShou(BigDecimal shiShou) {
        this.shiShou = shiShou;
    }

    public String getZhiFuFangShi() {
        return zhiFuFangShi;
    }

    public void setZhiFuFangShi(String zhiFuFangShi) {
        this.zhiFuFangShi = zhiFuFangShi;
    }

    public String getBeiZhu() {
        return beiZhu;
    }

    public void setBeiZhu(String beiZhu) {
        this.beiZhu = beiZhu;
    }

    public List<KaiDanXiangMuMingXi> getXiangMuMingXi() {
        return xiangMuMingXi;
    }

    public void setXiangMuMingXi(List<KaiDanXiangMuMingXi> xiangMuMingXi) {
        this.xiangMuMingXi = xiangMuMingXi;
    }

    public List<KaiDanHaoCaiMingXi> getHaoCaiMingXi() {
        return haoCaiMingXi;
    }

    public void setHaoCaiMingXi(List<KaiDanHaoCaiMingXi> haoCaiMingXi) {
        this.haoCaiMingXi = haoCaiMingXi;
    }
}
