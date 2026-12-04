package meijiequan.model;

import java.time.LocalDateTime;

public class MenDian {

    private Integer id;
    private String menDianMing;
    private String diZhi;
    private String dianHua;
    private String dianZhang;
    private String yingYeShiJian;
    private Integer gongWeiShu;
    private String zhuangTai;
    private LocalDateTime chuangJianShiJian;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getMenDianMing() {
        return menDianMing;
    }

    public void setMenDianMing(String menDianMing) {
        this.menDianMing = menDianMing;
    }

    public String getDiZhi() {
        return diZhi;
    }

    public void setDiZhi(String diZhi) {
        this.diZhi = diZhi;
    }

    public String getDianHua() {
        return dianHua;
    }

    public void setDianHua(String dianHua) {
        this.dianHua = dianHua;
    }

    public String getDianZhang() {
        return dianZhang;
    }

    public void setDianZhang(String dianZhang) {
        this.dianZhang = dianZhang;
    }

    public String getYingYeShiJian() {
        return yingYeShiJian;
    }

    public void setYingYeShiJian(String yingYeShiJian) {
        this.yingYeShiJian = yingYeShiJian;
    }

    public Integer getGongWeiShu() {
        return gongWeiShu;
    }

    public void setGongWeiShu(Integer gongWeiShu) {
        this.gongWeiShu = gongWeiShu;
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
