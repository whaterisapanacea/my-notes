package meijiequan.model;

import java.math.BigDecimal;
import java.time.LocalDateTime;

public class ChongZhiJiLu {

    private Integer id;
    private Integer huiYuanId;
    private BigDecimal chongZhiJinE;
    private BigDecimal zengSongJinE;
    private String zhiFuFangShi;
    private String caoZuoRen;
    private LocalDateTime chuangJianShiJian;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public Integer getHuiYuanId() {
        return huiYuanId;
    }

    public void setHuiYuanId(Integer huiYuanId) {
        this.huiYuanId = huiYuanId;
    }

    public BigDecimal getChongZhiJinE() {
        return chongZhiJinE;
    }

    public void setChongZhiJinE(BigDecimal chongZhiJinE) {
        this.chongZhiJinE = chongZhiJinE;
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

    public LocalDateTime getChuangJianShiJian() {
        return chuangJianShiJian;
    }

    public void setChuangJianShiJian(LocalDateTime chuangJianShiJian) {
        this.chuangJianShiJian = chuangJianShiJian;
    }
}
