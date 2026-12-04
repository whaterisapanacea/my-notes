package meijiequan.dao;

import meijiequan.model.XiTongPeiZhi;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Repository
public class XiTongPeiZhiDao {

    private final JdbcTemplate jdb;
    private final NamedParameterJdbcTemplate namedJdb;

    public XiTongPeiZhiDao(JdbcTemplate jdb, NamedParameterJdbcTemplate namedJdb) {
        this.jdb = jdb;
        this.namedJdb = namedJdb;
    }

    private static final RowMapper<XiTongPeiZhi> ZHEN = new RowMapper<XiTongPeiZhi>() {
        @Override
        public XiTongPeiZhi mapRow(ResultSet rs, int hang) throws SQLException {
            XiTongPeiZhi p = new XiTongPeiZhi();
            p.setId(rs.getInt("id"));
            p.setPeiZhiJian(rs.getString("pei_zhi_jian"));
            p.setPeiZhiMing(rs.getString("pei_zhi_ming"));
            p.setPeiZhiZhi(rs.getString("pei_zhi_zhi"));
            p.setFenZu(rs.getString("fen_zu"));
            p.setShuoMing(rs.getString("shuo_ming"));
            return p;
        }
    };

    public List<Map<String, Object>> chaXunList(String fenZu, String guanJianZi,
                                                int ye, int daXiao) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        StringBuilder tj = new StringBuilder(" WHERE 1=1 ");
        if (fenZu != null) {
            tj.append(" AND p.fen_zu = :fenZu ");
            canShu.put("fenZu", fenZu);
        }
        if (guanJianZi != null) {
            tj.append(" AND (p.pei_zhi_jian LIKE :kw OR p.pei_zhi_ming LIKE :kw "
                    + "OR p.pei_zhi_zhi LIKE :kw) ");
            canShu.put("kw", "%" + guanJianZi + "%");
        }
        canShu.put("zhanWei", (ye - 1) * daXiao);
        canShu.put("daXiao", daXiao);
        String sql = "SELECT p.id, p.pei_zhi_jian AS peiZhiJian, p.pei_zhi_ming AS peiZhiMing, "
                + "p.pei_zhi_zhi AS peiZhiZhi, p.fen_zu AS fenZu, p.shuo_ming AS shuoMing, "
                + "p.geng_xin_shi_jian AS gengXinShiJian FROM xi_tong_pei_zhi p " + tj
                + " ORDER BY p.fen_zu, p.id LIMIT :zhanWei, :daXiao";
        return namedJdb.queryForList(sql, canShu);
    }

    public long chaXunZongShu(String fenZu, String guanJianZi) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        StringBuilder tj = new StringBuilder(" WHERE 1=1 ");
        if (fenZu != null) {
            tj.append(" AND p.fen_zu = :fenZu ");
            canShu.put("fenZu", fenZu);
        }
        if (guanJianZi != null) {
            tj.append(" AND (p.pei_zhi_jian LIKE :kw OR p.pei_zhi_ming LIKE :kw "
                    + "OR p.pei_zhi_zhi LIKE :kw) ");
            canShu.put("kw", "%" + guanJianZi + "%");
        }
        Long c = namedJdb.queryForObject("SELECT COUNT(*) FROM xi_tong_pei_zhi p " + tj,
                canShu, Long.class);
        return c == null ? 0 : c;
    }

    public List<XiTongPeiZhi> chaXunQuanBu() {
        return jdb.query("SELECT * FROM xi_tong_pei_zhi ORDER BY fen_zu, id", ZHEN);
    }

    public List<String> chaXunFenZu() {
        return jdb.queryForList("SELECT DISTINCT fen_zu FROM xi_tong_pei_zhi ORDER BY fen_zu",
                String.class);
    }

    public XiTongPeiZhi chaXunById(int id) {
        List<XiTongPeiZhi> list = jdb.query("SELECT * FROM xi_tong_pei_zhi WHERE id = ?",
                ZHEN, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public String chaXianPeiZhiZhi(String peiZhiJian) {
        List<String> list = jdb.queryForList(
                "SELECT pei_zhi_zhi FROM xi_tong_pei_zhi WHERE pei_zhi_jian = ?",
                String.class, peiZhiJian);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public boolean peiZhiJianCunZai(String peiZhiJian, int exceptId) {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM xi_tong_pei_zhi WHERE pei_zhi_jian = ? AND id <> ?",
                Long.class, peiZhiJian, exceptId);
        return c != null && c > 0;
    }

    public void tianJia(XiTongPeiZhi p) {
        String sql = "INSERT INTO xi_tong_pei_zhi (pei_zhi_jian, pei_zhi_ming, pei_zhi_zhi, "
                + "fen_zu, shuo_ming) VALUES (?, ?, ?, ?, ?)";
        jdb.update(sql, p.getPeiZhiJian(), p.getPeiZhiMing(), p.getPeiZhiZhi(),
                p.getFenZu(), p.getShuoMing());
    }

    public void xiuGai(XiTongPeiZhi p) {
        String sql = "UPDATE xi_tong_pei_zhi SET pei_zhi_ming = ?, pei_zhi_zhi = ?, "
                + "fen_zu = ?, shuo_ming = ?, "
                + "geng_xin_shi_jian = datetime('now','localtime') WHERE id = ?";
        jdb.update(sql, p.getPeiZhiMing(), p.getPeiZhiZhi(), p.getFenZu(), p.getShuoMing(),
                p.getId());
    }

    public void shanChu(int id) {
        jdb.update("DELETE FROM xi_tong_pei_zhi WHERE id = ?", id);
    }
}
