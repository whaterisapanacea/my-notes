package meijiequan.model;

import java.time.LocalDateTime;

public class HaoCaiLiuShui {

    private Integer id;
    private Integer haoCaiId;
    private String leiXing;
    private Integer shuLiang;
    private Integer qianKuCun;
    private Integer houKuCun;
    private String guanLianGongDan;
    private String caoZuoRen;
    private LocalDateTime chuangJianShiJian;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public Integer getHaoCaiId() {
        return haoCaiId;
    }

    public void setHaoCaiId(Integer haoCaiId) {
        this.haoCaiId = haoCaiId;
    }

    public String getLeiXing() {
        return leiXing;
    }

    public void setLeiXing(String leiXing) {
        this.leiXing = leiXing;
    }

    public Integer getShuLiang() {
        return shuLiang;
    }

    public void setShuLiang(Integer shuLiang) {
        this.shuLiang = shuLiang;
    }

    public Integer getQianKuCun() {
        return qianKuCun;
    }

    public void setQianKuCun(Integer qianKuCun) {
        this.qianKuCun = qianKuCun;
    }

    public Integer getHouKuCun() {
        return houKuCun;
    }

    public void setHouKuCun(Integer houKuCun) {
        this.houKuCun = houKuCun;
    }

    public String getGuanLianGongDan() {
        return guanLianGongDan;
    }

    public void setGuanLianGongDan(String guanLianGongDan) {
        this.guanLianGongDan = guanLianGongDan;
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
