package meijiequan.model;

import java.time.LocalDateTime;

public class XiTongPeiZhi {

    private Integer id;
    private String peiZhiJian;
    private String peiZhiMing;
    private String peiZhiZhi;
    private String fenZu;
    private String shuoMing;
    private LocalDateTime gengXinShiJian;

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getPeiZhiJian() {
        return peiZhiJian;
    }

    public void setPeiZhiJian(String peiZhiJian) {
        this.peiZhiJian = peiZhiJian;
    }

    public String getPeiZhiMing() {
        return peiZhiMing;
    }

    public void setPeiZhiMing(String peiZhiMing) {
        this.peiZhiMing = peiZhiMing;
    }

    public String getPeiZhiZhi() {
        return peiZhiZhi;
    }

    public void setPeiZhiZhi(String peiZhiZhi) {
        this.peiZhiZhi = peiZhiZhi;
    }

    public String getFenZu() {
        return fenZu;
    }

    public void setFenZu(String fenZu) {
        this.fenZu = fenZu;
    }

    public String getShuoMing() {
        return shuoMing;
    }

    public void setShuoMing(String shuoMing) {
        this.shuoMing = shuoMing;
    }

    public LocalDateTime getGengXinShiJian() {
        return gengXinShiJian;
    }

    public void setGengXinShiJian(LocalDateTime gengXinShiJian) {
        this.gengXinShiJian = gengXinShiJian;
    }
}
