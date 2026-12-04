package meijiequan.model;

import java.time.LocalDate;
import java.time.LocalDateTime;

public class FaXingShi {

    private Integer id;
    private String gongHao;
    private String xingMing;
    private String dianHua;
    private String zhiJi;
    private String shanChang;
    private Integer menDianId;
    private java.math.BigDecimal tiCheng;
    private LocalDate ruZhiRiQi;
    private String zhuangTai;
    private String beiZhu;
    private LocalDateTime chuangJianShiJian;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getGongHao() {
        return gongHao;
    }

    public void setGongHao(String gongHao) {
        this.gongHao = gongHao;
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

    public String getZhiJi() {
        return zhiJi;
    }

    public void setZhiJi(String zhiJi) {
        this.zhiJi = zhiJi;
    }

    public String getShanChang() {
        return shanChang;
    }

    public void setShanChang(String shanChang) {
        this.shanChang = shanChang;
    }

    public Integer getMenDianId() {
        return menDianId;
    }

    public void setMenDianId(Integer menDianId) {
        this.menDianId = menDianId;
    }

    public java.math.BigDecimal getTiCheng() {
        return tiCheng;
    }

    public void setTiCheng(java.math.BigDecimal tiCheng) {
        this.tiCheng = tiCheng;
    }

    public LocalDate getRuZhiRiQi() {
        return ruZhiRiQi;
    }

    public void setRuZhiRiQi(LocalDate ruZhiRiQi) {
        this.ruZhiRiQi = ruZhiRiQi;
    }

    public String getZhuangTai() {
        return zhuangTai;
    }

    public void setZhuangTai(String zhuangTai) {
        this.zhuangTai = zhuangTai;
    }

    public String getBeiZhu() {
        return beiZhu;
    }

    public void setBeiZhu(String beiZhu) {
        this.beiZhu = beiZhu;
    }

    public LocalDateTime getChuangJianShiJian() {
        return chuangJianShiJian;
    }

    public void setChuangJianShiJian(LocalDateTime chuangJianShiJian) {
        this.chuangJianShiJian = chuangJianShiJian;
    }
}
