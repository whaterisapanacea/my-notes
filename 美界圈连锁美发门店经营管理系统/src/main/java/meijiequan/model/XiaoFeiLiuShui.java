package meijiequan.model;

import java.math.BigDecimal;
import java.time.LocalDateTime;

public class XiaoFeiLiuShui {

    private Integer id;
    private Integer huiYuanId;
    private String gongDanHao;
    private BigDecimal xiaoFeiJinE;
    private BigDecimal yuEAfter;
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

    public String getGongDanHao() {
        return gongDanHao;
    }

    public void setGongDanHao(String gongDanHao) {
        this.gongDanHao = gongDanHao;
    }

    public BigDecimal getXiaoFeiJinE() {
        return xiaoFeiJinE;
    }

    public void setXiaoFeiJinE(BigDecimal xiaoFeiJinE) {
        this.xiaoFeiJinE = xiaoFeiJinE;
    }

    public BigDecimal getYuEAfter() {
        return yuEAfter;
    }

    public void setYuEAfter(BigDecimal yuEAfter) {
        this.yuEAfter = yuEAfter;
    }

    public LocalDateTime getChuangJianShiJian() {
        return chuangJianShiJian;
    }

    public void setChuangJianShiJian(LocalDateTime chuangJianShiJian) {
        this.chuangJianShiJian = chuangJianShiJian;
    }
}
