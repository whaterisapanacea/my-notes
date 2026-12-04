package meijiequan.model;

import java.math.BigDecimal;

public class GongDanHaoCai {

    private Integer id;
    private Integer gongDanId;
    private Integer haoCaiId;
    private String haoCaiMing;
    private BigDecimal danJia;
    private Integer shuLiang;
    private BigDecimal jinE;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public Integer getGongDanId() {
        return gongDanId;
    }

    public void setGongDanId(Integer gongDanId) {
        this.gongDanId = gongDanId;
    }

    public Integer getHaoCaiId() {
        return haoCaiId;
    }

    public void setHaoCaiId(Integer haoCaiId) {
        this.haoCaiId = haoCaiId;
    }

    public String getHaoCaiMing() {
        return haoCaiMing;
    }

    public void setHaoCaiMing(String haoCaiMing) {
        this.haoCaiMing = haoCaiMing;
    }

    public BigDecimal getDanJia() {
        return danJia;
    }

    public void setDanJia(BigDecimal danJia) {
        this.danJia = danJia;
    }

    public Integer getShuLiang() {
        return shuLiang;
    }

    public void setShuLiang(Integer shuLiang) {
        this.shuLiang = shuLiang;
    }

    public BigDecimal getJinE() {
        return jinE;
    }

    public void setJinE(BigDecimal jinE) {
        this.jinE = jinE;
    }
}
