package meijiequan.model;

import java.math.BigDecimal;

public class XiangMu {

    private Integer id;
    private String xiangMuBianMa;
    private String xiangMuMing;
    private String fenLei;
    private BigDecimal biaoZhunJia;
    private BigDecimal huiYuanJia;
    private Integer shiChang;
    private BigDecimal haoCaiChengBen;
    private String zhuangTai;
    private String shuoMing;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getXiangMuBianMa() {
        return xiangMuBianMa;
    }

    public void setXiangMuBianMa(String xiangMuBianMa) {
        this.xiangMuBianMa = xiangMuBianMa;
    }

    public String getXiangMuMing() {
        return xiangMuMing;
    }

    public void setXiangMuMing(String xiangMuMing) {
        this.xiangMuMing = xiangMuMing;
    }

    public String getFenLei() {
        return fenLei;
    }

    public void setFenLei(String fenLei) {
        this.fenLei = fenLei;
    }

    public BigDecimal getBiaoZhunJia() {
        return biaoZhunJia;
    }

    public void setBiaoZhunJia(BigDecimal biaoZhunJia) {
        this.biaoZhunJia = biaoZhunJia;
    }

    public BigDecimal getHuiYuanJia() {
        return huiYuanJia;
    }

    public void setHuiYuanJia(BigDecimal huiYuanJia) {
        this.huiYuanJia = huiYuanJia;
    }

    public Integer getShiChang() {
        return shiChang;
    }

    public void setShiChang(Integer shiChang) {
        this.shiChang = shiChang;
    }

    public BigDecimal getHaoCaiChengBen() {
        return haoCaiChengBen;
    }

    public void setHaoCaiChengBen(BigDecimal haoCaiChengBen) {
        this.haoCaiChengBen = haoCaiChengBen;
    }

    public String getZhuangTai() {
        return zhuangTai;
    }

    public void setZhuangTai(String zhuangTai) {
        this.zhuangTai = zhuangTai;
    }

    public String getShuoMing() {
        return shuoMing;
    }

    public void setShuoMing(String shuoMing) {
        this.shuoMing = shuoMing;
    }
}
