package meijiequan.model;

import java.math.BigDecimal;

public class ChongZhiDan {

    private Integer huiYuanId;
    private BigDecimal jinE;
    private BigDecimal zengSongJinE;
    private String zhiFuFangShi;
    private String caoZuoRen;

    public Integer getHuiYuanId() {
        return huiYuanId;
    }

    public void setHuiYuanId(Integer huiYuanId) {
        this.huiYuanId = huiYuanId;
    }

    public BigDecimal getJinE() {
        return jinE;
    }

    public void setJinE(BigDecimal jinE) {
        this.jinE = jinE;
    }

    public BigDecimal getZengSongJinE() {
        return zengSongJinE;
    }

    public void setZengSongJinE(BigDecimal zengSongJinE) {
        this.zengSongJinE = zengSongJinE;
    }

    public String getZhiFuFangShi() {
        return zhiFuFangShi;
    }

    public void setZhiFuFangShi(String zhiFuFangShi) {
        this.zhiFuFangShi = zhiFuFangShi;
    }

    public String getCaoZuoRen() {
        return caoZuoRen;
    }

    public void setCaoZuoRen(String caoZuoRen) {
        this.caoZuoRen = caoZuoRen;
    }
}
