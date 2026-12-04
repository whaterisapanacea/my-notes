package meijiequan.model;

import java.time.LocalDateTime;

public class YuYue {

    private Integer id;
    private String yuYueHao;
    private String guKeXingMing;
    private String guKeDianHua;
    private Integer menDianId;
    private Integer faXingShiId;
    private Integer xiangMuId;
    private String gongWeiHao;
    private LocalDateTime yuYueShiJian;
    private Integer yuJiShiChang;
    private String zhuangTai;
    private String beiZhu;
    private LocalDateTime chuangJianShiJian;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getYuYueHao() {
        return yuYueHao;
    }

    public void setYuYueHao(String yuYueHao) {
        this.yuYueHao = yuYueHao;
    }

    public String getGuKeXingMing() {
        return guKeXingMing;
    }

    public void setGuKeXingMing(String guKeXingMing) {
        this.guKeXingMing = guKeXingMing;
    }

    public String getGuKeDianHua() {
        return guKeDianHua;
    }

    public void setGuKeDianHua(String guKeDianHua) {
        this.guKeDianHua = guKeDianHua;
    }

    public Integer getMenDianId() {
        return menDianId;
    }

    public void setMenDianId(Integer menDianId) {
        this.menDianId = menDianId;
    }

    public Integer getFaXingShiId() {
        return faXingShiId;
    }

    public void setFaXingShiId(Integer faXingShiId) {
        this.faXingShiId = faXingShiId;
    }

    public Integer getXiangMuId() {
        return xiangMuId;
    }

    public void setXiangMuId(Integer xiangMuId) {
        this.xiangMuId = xiangMuId;
    }

    public String getGongWeiHao() {
        return gongWeiHao;
    }

    public void setGongWeiHao(String gongWeiHao) {
        this.gongWeiHao = gongWeiHao;
    }

    public LocalDateTime getYuYueShiJian() {
        return yuYueShiJian;
    }

    public void setYuYueShiJian(LocalDateTime yuYueShiJian) {
        this.yuYueShiJian = yuYueShiJian;
    }

    public Integer getYuJiShiChang() {
        return yuJiShiChang;
    }

    public void setYuJiShiChang(Integer yuJiShiChang) {
        this.yuJiShiChang = yuJiShiChang;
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
