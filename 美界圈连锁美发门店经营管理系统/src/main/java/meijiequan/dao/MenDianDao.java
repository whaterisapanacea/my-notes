package meijiequan.dao;

import meijiequan.model.MenDian;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;

@Repository
public class MenDianDao {

    private final JdbcTemplate jdb;

    public MenDianDao(JdbcTemplate jdb) {
        this.jdb = jdb;
    }

    private static final RowMapper<MenDian> ZHEN = new RowMapper<MenDian>() {
        @Override
        public MenDian mapRow(ResultSet rs, int hang) throws SQLException {
            MenDian m = new MenDian();
            m.setId(rs.getInt("id"));
            m.setMenDianMing(rs.getString("men_dian_ming"));
            m.setDiZhi(rs.getString("di_zhi"));
            m.setDianHua(rs.getString("dian_hua"));
            m.setDianZhang(rs.getString("dian_zhang"));
            m.setYingYeShiJian(rs.getString("ying_ye_shi_jian"));
            m.setGongWeiShu(rs.getInt("gong_wei_shu"));
            m.setZhuangTai(rs.getString("zhuang_tai"));
            return m;
        }
    };

    public List<MenDian> chaXunQuanBu() {
        return jdb.query("SELECT * FROM men_dian ORDER BY id", ZHEN);
    }

    public List<MenDian> chaXunJingYingZhong() {
        return jdb.query("SELECT * FROM men_dian WHERE zhuang_tai = '营业中' ORDER BY id", ZHEN);
    }

    public MenDian chaXunById(int id) {
        List<MenDian> list = jdb.query("SELECT * FROM men_dian WHERE id = ?", ZHEN, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public int chaXunGongWeiShu(int menDianId) {
        Integer c = jdb.queryForObject("SELECT gong_wei_shu FROM men_dian WHERE id = ?",
                Integer.class, menDianId);
        return c == null ? 0 : c;
    }

    public boolean mingChengCunZai(String mingCheng, int exceptId) {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM men_dian WHERE men_dian_ming = ? AND id <> ?",
                Long.class, mingCheng, exceptId);
        return c != null && c > 0;
    }

    public void tianJia(MenDian m) {
        String sql = "INSERT INTO men_dian (men_dian_ming, di_zhi, dian_hua, dian_zhang, "
                + "ying_ye_shi_jian, gong_wei_shu, zhuang_tai) VALUES (?, ?, ?, ?, ?, ?, ?)";
        jdb.update(sql, m.getMenDianMing(), m.getDiZhi(), m.getDianHua(), m.getDianZhang(),
                m.getYingYeShiJian(), m.getGongWeiShu(), m.getZhuangTai());
    }

    public void xiuGai(MenDian m) {
        String sql = "UPDATE men_dian SET men_dian_ming = ?, di_zhi = ?, dian_hua = ?, "
                + "dian_zhang = ?, ying_ye_shi_jian = ?, gong_wei_shu = ?, zhuang_tai = ? "
                + "WHERE id = ?";
        jdb.update(sql, m.getMenDianMing(), m.getDiZhi(), m.getDianHua(), m.getDianZhang(),
                m.getYingYeShiJian(), m.getGongWeiShu(), m.getZhuangTai(), m.getId());
    }

    public void shanChu(int id) {
        jdb.update("DELETE FROM men_dian WHERE id = ?", id);
    }

    // 门店下面有人就不能删
    public long chaXunFaXingShiShu(int menDianId) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM fa_xing_shi WHERE men_dian_id = ?",
                Long.class, menDianId);
        return c == null ? 0 : c;
    }

    public long chaXunHuiYuanShu(int menDianId) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM hui_yuan WHERE men_dian_id = ?",
                Long.class, menDianId);
        return c == null ? 0 : c;
    }

    public long chaXunGongDanShu(int menDianId) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM gong_dan WHERE men_dian_id = ?",
                Long.class, menDianId);
        return c == null ? 0 : c;
    }
}
