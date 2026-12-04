package meijiequan.model;

import java.math.BigDecimal;
import java.time.LocalDateTime;

public class GongDan {

    private Integer id;
    private String gongDanHao;
    private Integer huiYuanId;
    private String guKeXingMing;
    private Integer menDianId;
    private Integer faXingShiId;
    private BigDecimal yuanJiaHeJi;
    private BigDecimal zheKou;
    private BigDecimal yingShou;
    private BigDecimal shiShou;
    private String zhiFuFangShi;
    private Integer pingFen;
    private String pingJia;
    private String zhuangTai;
    private String beiZhu;
    private LocalDateTime kaiDanShiJian;
    private LocalDateTime tuiDanShiJian;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getGongDanHao() {
        return gongDanHao;
    }

    public void setGongDanHao(String gongDanHao) {
        this.gongDanHao = gongDanHao;
    }

    public Integer getHuiYuanId() {
        return huiYuanId;
    }

    public void setHuiYuanId(Integer huiYuanId) {
        this.huiYuanId = huiYuanId;
    }

    public String getGuKeXingMing() {
        return guKeXingMing;
    }

    public void setGuKeXingMing(String guKeXingMing) {
        this.guKeXingMing = guKeXingMing;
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

    public BigDecimal getYuanJiaHeJi() {
        return yuanJiaHeJi;
    }

    public void setYuanJiaHeJi(BigDecimal yuanJiaHeJi) {
        this.yuanJiaHeJi = yuanJiaHeJi;
    }

    public BigDecimal getZheKou() {
        return zheKou;
    }

    public void setZheKou(BigDecimal zheKou) {
        this.zheKou = zheKou;
    }

    public BigDecimal getYingShou() {
        return yingShou;
    }

    public void setYingShou(BigDecimal yingShou) {
        this.yingShou = yingShou;
    }

    public BigDecimal getShiShou() {
        return shiShou;
    }

    public void setShiShou(BigDecimal shiShou) {
        this.shiShou = shiShou;
    }

    public String getZhiFuFangShi() {
        return zhiFuFangShi;
    }

    public void setZhiFuFangShi(String zhiFuFangShi) {
        this.zhiFuFangShi = zhiFuFangShi;
    }

    public Integer getPingFen() {
        return pingFen;
    }

    public void setPingFen(Integer pingFen) {
        this.pingFen = pingFen;
    }

    public String getPingJia() {
        return pingJia;
    }

    public void setPingJia(String pingJia) {
        this.pingJia = pingJia;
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

    public LocalDateTime getKaiDanShiJian() {
        return kaiDanShiJian;
    }

    public void setKaiDanShiJian(LocalDateTime kaiDanShiJian) {
        this.kaiDanShiJian = kaiDanShiJian;
    }

    public LocalDateTime getTuiDanShiJian() {
        return tuiDanShiJian;
    }

    public void setTuiDanShiJian(LocalDateTime tuiDanShiJian) {
        this.tuiDanShiJian = tuiDanShiJian;
    }
}
