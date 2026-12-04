package meijiequan.model;

import java.math.BigDecimal;

public class GongDanXiangMu {

    private Integer id;
    private Integer gongDanId;
    private Integer xiangMuId;
    private String xiangMuMing;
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

    public Integer getXiangMuId() {
        return xiangMuId;
    }

    public void setXiangMuId(Integer xiangMuId) {
        this.xiangMuId = xiangMuId;
    }

    public String getXiangMuMing() {
        return xiangMuMing;
    }

    public void setXiangMuMing(String xiangMuMing) {
        this.xiangMuMing = xiangMuMing;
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
