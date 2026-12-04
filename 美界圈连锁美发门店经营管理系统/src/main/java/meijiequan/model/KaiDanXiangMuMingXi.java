package meijiequan.model;

import java.math.BigDecimal;

public class KaiDanXiangMuMingXi {

    private Integer xiangMuId;
    private BigDecimal danJia;
    private Integer shuLiang;

    public Integer getXiangMuId() {
        return xiangMuId;
    }

    public void setXiangMuId(Integer xiangMuId) {
        this.xiangMuId = xiangMuId;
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
}
