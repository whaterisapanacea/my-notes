package meijiequan.dao;

import meijiequan.common.ShuJuGongJu;
import meijiequan.model.GongDan;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.jdbc.support.KeyHolder;
import org.springframework.stereotype.Repository;

import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.sql.Types;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Repository
public class GongDanDao {

    private final JdbcTemplate jdb;
    private final NamedParameterJdbcTemplate namedJdb;

    public GongDanDao(JdbcTemplate jdb, NamedParameterJdbcTemplate namedJdb) {
        this.jdb = jdb;
        this.namedJdb = namedJdb;
    }

    private static final RowMapper<GongDan> ZHEN = new RowMapper<GongDan>() {
        @Override
        public GongDan mapRow(ResultSet rs, int hang) throws SQLException {
            GongDan g = new GongDan();
            g.setId(rs.getInt("id"));
            g.setGongDanHao(rs.getString("gong_dan_hao"));
            g.setHuiYuanId(rs.getObject("hui_yuan_id") == null
                    ? null : rs.getInt("hui_yuan_id"));
            g.setGuKeXingMing(rs.getString("gu_ke_xing_ming"));
            g.setMenDianId(rs.getInt("men_dian_id"));
            g.setFaXingShiId(rs.getInt("fa_xing_shi_id"));
            g.setYuanJiaHeJi(rs.getBigDecimal("yuan_jia_he_ji"));
            g.setZheKou(rs.getBigDecimal("zhe_kou"));
            g.setYingShou(rs.getBigDecimal("ying_shou"));
            g.setShiShou(rs.getBigDecimal("shi_shou"));
            g.setZhiFuFangShi(rs.getString("zhi_fu_fang_shi"));
            g.setPingFen(rs.getObject("ping_fen") == null ? null : rs.getInt("ping_fen"));
            g.setPingJia(rs.getString("ping_jia"));
            g.setZhuangTai(rs.getString("zhuang_tai"));
            g.setBeiZhu(rs.getString("bei_zhu"));
            g.setKaiDanShiJian(ShuJuGongJu.quLocalDateTime(rs.getString("kai_dan_shi_jian")));
            g.setTuiDanShiJian(ShuJuGongJu.quLocalDateTime(rs.getString("tui_dan_shi_jian")));
            return g;
        }
    };

    private String whereTiaoJian(String kaiShi, String jieShu, Integer menDianId,
                                 Integer faXingShiId, String zhiFuFangShi, String zhuangTai,
                                 String guanJianZi, Map<String, Object> canShu) {
        StringBuilder tj = new StringBuilder(" WHERE 1=1 ");
        if (kaiShi != null) {
            tj.append(" AND g.kai_dan_shi_jian >= :kaiShi ");
            canShu.put("kaiShi", kaiShi);
        }
        if (jieShu != null) {
            tj.append(" AND g.kai_dan_shi_jian <= :jieShu ");
            canShu.put("jieShu", jieShu);
        }
        if (menDianId != null) {
            tj.append(" AND g.men_dian_id = :menDianId ");
            canShu.put("menDianId", menDianId);
        }
        if (faXingShiId != null) {
            tj.append(" AND g.fa_xing_shi_id = :faXingShiId ");
            canShu.put("faXingShiId", faXingShiId);
        }
        if (zhiFuFangShi != null) {
            tj.append(" AND g.zhi_fu_fang_shi = :zhiFuFangShi ");
            canShu.put("zhiFuFangShi", zhiFuFangShi);
        }
        if (zhuangTai != null) {
            tj.append(" AND g.zhuang_tai = :zhuangTai ");
            canShu.put("zhuangTai", zhuangTai);
        }
        if (guanJianZi != null) {
            tj.append(" AND (g.gong_dan_hao LIKE :kw OR g.gu_ke_xing_ming LIKE :kw) ");
            canShu.put("kw", "%" + guanJianZi + "%");
        }
        return tj.toString();
    }

    public List<Map<String, Object>> chaXunList(String kaiShi, String jieShu, Integer menDianId,
                                                Integer faXingShiId, String zhiFuFangShi,
                                                String zhuangTai, String guanJianZi,
                                                int ye, int daXiao) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, faXingShiId, zhiFuFangShi,
                zhuangTai, guanJianZi, canShu);
        canShu.put("zhanWei", (ye - 1) * daXiao);
        canShu.put("daXiao", daXiao);
        String sql = "SELECT g.id, g.gong_dan_hao AS gongDanHao, g.hui_yuan_id AS huiYuanId, "
                + "h.ka_hao AS huiYuanKaHao, g.gu_ke_xing_ming AS guKeXingMing, "
                + "g.men_dian_id AS menDianId, m.men_dian_ming AS menDianMing, "
                + "g.fa_xing_shi_id AS faXingShiId, f.xing_ming AS faXingShiXingMing, "
                + "g.yuan_jia_he_ji AS yuanJiaHeJi, g.zhe_kou AS zheKou, "
                + "g.ying_shou AS yingShou, g.shi_shou AS shiShou, "
                + "g.zhi_fu_fang_shi AS zhiFuFangShi, g.ping_fen AS pingFen, "
                + "g.ping_jia AS pingJia, g.zhuang_tai AS zhuangTai, g.bei_zhu AS beiZhu, "
                + "g.kai_dan_shi_jian AS kaiDanShiJian, g.tui_dan_shi_jian AS tuiDanShiJian "
                + "FROM gong_dan g "
                + "LEFT JOIN men_dian m ON g.men_dian_id = m.id "
                + "LEFT JOIN fa_xing_shi f ON g.fa_xing_shi_id = f.id "
                + "LEFT JOIN hui_yuan h ON g.hui_yuan_id = h.id "
                + tj + " ORDER BY g.kai_dan_shi_jian DESC, g.id DESC LIMIT :zhanWei, :daXiao";
        return namedJdb.queryForList(sql, canShu);
    }

    public long chaXunZongShu(String kaiShi, String jieShu, Integer menDianId,
                              Integer faXingShiId, String zhiFuFangShi, String zhuangTai,
                              String guanJianZi) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, faXingShiId, zhiFuFangShi,
                zhuangTai, guanJianZi, canShu);
        Long c = namedJdb.queryForObject("SELECT COUNT(*) FROM gong_dan g " + tj, canShu, Long.class);
        return c == null ? 0 : c;
    }

    public GongDan chaXunById(int id) {
        List<GongDan> list = jdb.query("SELECT * FROM gong_dan WHERE id = ?", ZHEN, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public List<Map<String, Object>> chaXunXiangMuMingXi(int gongDanId) {
        String sql = "SELECT id, xiang_mu_id AS xiangMuId, xiang_mu_ming AS xiangMuMing, "
                + "dan_jia AS danJia, shu_liang AS shuLiang, jin_e AS jinE "
                + "FROM gong_dan_xiang_mu WHERE gong_dan_id = ? ORDER BY id";
        return jdb.queryForList(sql, gongDanId);
    }

    public List<Map<String, Object>> chaXunHaoCaiMingXi(int gongDanId) {
        String sql = "SELECT id, hao_cai_id AS haoCaiId, hao_cai_ming AS haoCaiMing, "
                + "dan_jia AS danJia, shu_liang AS shuLiang, jin_e AS jinE "
                + "FROM gong_dan_hao_cai WHERE gong_dan_id = ? ORDER BY id";
        return jdb.queryForList(sql, gongDanId);
    }

    // 工单主单插完要拿到 id，明细和流水都指着它
    public void tianJia(GongDan g) {
        String sql = "INSERT INTO gong_dan (gong_dan_hao, hui_yuan_id, gu_ke_xing_ming, "
                + "men_dian_id, fa_xing_shi_id, yuan_jia_he_ji, zhe_kou, ying_shou, shi_shou, "
                + "zhi_fu_fang_shi, zhuang_tai, bei_zhu, kai_dan_shi_jian) "
                + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        GeneratedKeyHolder key = new GeneratedKeyHolder();
        jdb.update(con -> {
            PreparedStatement ps = con.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS);
            ps.setString(1, g.getGongDanHao());
            if (g.getHuiYuanId() == null) {
                ps.setNull(2, Types.INTEGER);
            } else {
                ps.setInt(2, g.getHuiYuanId());
            }
            ps.setString(3, g.getGuKeXingMing());
            ps.setInt(4, g.getMenDianId());
            ps.setInt(5, g.getFaXingShiId());
            ps.setBigDecimal(6, g.getYuanJiaHeJi());
            ps.setBigDecimal(7, g.getZheKou());
            ps.setBigDecimal(8, g.getYingShou());
            ps.setBigDecimal(9, g.getShiShou());
            ps.setString(10, g.getZhiFuFangShi());
            ps.setString(11, g.getZhuangTai());
            ps.setString(12, g.getBeiZhu());
            ps.setString(13, ShuJuGongJu.paiShiShiJian(g.getKaiDanShiJian()));
            return ps;
        }, key);
        Number keyZhi = key.getKey();
        if (keyZhi != null) {
            g.setId(keyZhi.intValue());
        }
    }

    public int chaXunGongDanHaoShu(String qian) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM gong_dan WHERE gong_dan_hao LIKE ?",
                Long.class, qian + "%");
        return c == null ? 0 : c.intValue();
    }

    public void tianJiaXiangMuMingXi(int gongDanId, int xiangMuId, String xiangMuMing,
                                     java.math.BigDecimal danJia, int shuLiang,
                                     java.math.BigDecimal jinE) {
        String sql = "INSERT INTO gong_dan_xiang_mu (gong_dan_id, xiang_mu_id, xiang_mu_ming, "
                + "dan_jia, shu_liang, jin_e) VALUES (?, ?, ?, ?, ?, ?)";
        jdb.update(sql, gongDanId, xiangMuId, xiangMuMing, danJia, shuLiang, jinE);
    }

    public void tianJiaHaoCaiMingXi(int gongDanId, int haoCaiId, String haoCaiMing,
                                    java.math.BigDecimal danJia, int shuLiang,
                                    java.math.BigDecimal jinE) {
        String sql = "INSERT INTO gong_dan_hao_cai (gong_dan_id, hao_cai_id, hao_cai_ming, "
                + "dan_jia, shu_liang, jin_e) VALUES (?, ?, ?, ?, ?, ?)";
        jdb.update(sql, gongDanId, haoCaiId, haoCaiMing, danJia, shuLiang, jinE);
    }

    public void sheZhiPingJia(int id, int pingFen, String pingJia) {
        jdb.update("UPDATE gong_dan SET ping_fen = ?, ping_jia = ? WHERE id = ?",
                pingFen, pingJia, id);
    }

    public void gaiZhuangTai(int id, String zhuangTai) {
        jdb.update("UPDATE gong_dan SET zhuang_tai = ?, "
                + "tui_dan_shi_jian = datetime('now','localtime') WHERE id = ?",
                zhuangTai, id);
    }

    public void gengXinBeiZhu(int id, String beiZhu) {
        jdb.update("UPDATE gong_dan SET bei_zhu = ? WHERE id = ?", beiZhu, id);
    }

    public boolean gongDanHaoCunZai(String gongDanHao) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM gong_dan WHERE gong_dan_hao = ?",
                Long.class, gongDanHao);
        return c != null && c > 0;
    }

    public long chaXunWeiWanChengGongDan(int huiYuanId) {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM gong_dan WHERE hui_yuan_id = ? AND zhuang_tai = '已收款'",
                Long.class, huiYuanId);
        return c == null ? 0 : c;
    }

    // 首页概览用
    public long chaXunJinTianKaiDanShu() {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM gong_dan WHERE date(kai_dan_shi_jian) = date('now','localtime') "
                        + "AND zhuang_tai = '已收款'", Long.class);
        return c == null ? 0 : c;
    }

    public java.math.BigDecimal chaXunJinTianShiShou() {
        java.math.BigDecimal c = jdb.queryForObject(
                "SELECT COALESCE(SUM(shi_shou), 0) FROM gong_dan "
                        + "WHERE date(kai_dan_shi_jian) = date('now','localtime') AND zhuang_tai = '已收款'",
                java.math.BigDecimal.class);
        return c == null ? java.math.BigDecimal.ZERO : c;
    }
}
