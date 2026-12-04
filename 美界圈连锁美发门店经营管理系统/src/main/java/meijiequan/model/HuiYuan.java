package meijiequan.model;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

public class HuiYuan {

    private Integer id;
    private String kaHao;
    private String xingMing;
    private String dianHua;
    private String dengJi;
    private BigDecimal yuE;
    private BigDecimal leiJiChongZhi;
    private BigDecimal leiJiXiaoFei;
    private Integer menDianId;
    private LocalDate kaiKaRiQi;
    private String zhuangTai;
    private LocalDateTime chuangJianShiJian;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getKaHao() {
        return kaHao;
    }

    public void setKaHao(String kaHao) {
        this.kaHao = kaHao;
    }

    public String getXingMing() {
        return xingMing;
    }

    public void setXingMing(String xingMing) {
        this.xingMing = xingMing;
    }

    public String getDianHua() {
        return dianHua;
    }

    public void setDianHua(String dianHua) {
        this.dianHua = dianHua;
    }

    public String getDengJi() {
        return dengJi;
    }

    public void setDengJi(String dengJi) {
        this.dengJi = dengJi;
    }

    public BigDecimal getYuE() {
        return yuE;
    }

    public void setYuE(BigDecimal yuE) {
        this.yuE = yuE;
    }

    public BigDecimal getLeiJiChongZhi() {
        return leiJiChongZhi;
    }

    public void setLeiJiChongZhi(BigDecimal leiJiChongZhi) {
        this.leiJiChongZhi = leiJiChongZhi;
    }

    public BigDecimal getLeiJiXiaoFei() {
        return leiJiXiaoFei;
    }

    public void setLeiJiXiaoFei(BigDecimal leiJiXiaoFei) {
        this.leiJiXiaoFei = leiJiXiaoFei;
    }

    public Integer getMenDianId() {
        return menDianId;
    }

    public void setMenDianId(Integer menDianId) {
        this.menDianId = menDianId;
    }

    public LocalDate getKaiKaRiQi() {
        return kaiKaRiQi;
    }

    public void setKaiKaRiQi(LocalDate kaiKaRiQi) {
        this.kaiKaRiQi = kaiKaRiQi;
    }

    public String getZhuangTai() {
        return zhuangTai;
    }

    public void setZhuangTai(String zhuangTai) {
        this.zhuangTai = zhuangTai;
    }

    public LocalDateTime getChuangJianShiJian() {
        return chuangJianShiJian;
    }

    public void setChuangJianShiJian(LocalDateTime chuangJianShiJian) {
        this.chuangJianShiJian = chuangJianShiJian;
    }
}
