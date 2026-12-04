package meijiequan.dao;

import meijiequan.model.ChongZhiJiLu;
import meijiequan.common.ShuJuGongJu;
import meijiequan.model.HuiYuan;
import meijiequan.model.XiaoFeiLiuShui;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Repository
public class HuiYuanDao {

    private final JdbcTemplate jdb;
    private final NamedParameterJdbcTemplate namedJdb;

    public HuiYuanDao(JdbcTemplate jdb, NamedParameterJdbcTemplate namedJdb) {
        this.jdb = jdb;
        this.namedJdb = namedJdb;
    }

    private static final RowMapper<HuiYuan> ZHEN = new RowMapper<HuiYuan>() {
        @Override
        public HuiYuan mapRow(ResultSet rs, int hang) throws SQLException {
            HuiYuan h = new HuiYuan();
            h.setId(rs.getInt("id"));
            h.setKaHao(rs.getString("ka_hao"));
            h.setXingMing(rs.getString("xing_ming"));
            h.setDianHua(rs.getString("dian_hua"));
            h.setDengJi(rs.getString("deng_ji"));
            h.setYuE(rs.getBigDecimal("yu_e"));
            h.setLeiJiChongZhi(rs.getBigDecimal("lei_ji_chong_zhi"));
            h.setLeiJiXiaoFei(rs.getBigDecimal("lei_ji_xiao_fei"));
            h.setMenDianId(rs.getInt("men_dian_id"));
            h.setKaiKaRiQi(ShuJuGongJu.quLocalDate(rs.getString("kai_ka_ri_qi")));
            h.setZhuangTai(rs.getString("zhuang_tai"));
            return h;
        }
    };

    private static final RowMapper<ChongZhiJiLu> CZ = new RowMapper<ChongZhiJiLu>() {
        @Override
        public ChongZhiJiLu mapRow(ResultSet rs, int hang) throws SQLException {
            ChongZhiJiLu c = new ChongZhiJiLu();
            c.setId(rs.getInt("id"));
            c.setHuiYuanId(rs.getInt("hui_yuan_id"));
            c.setChongZhiJinE(rs.getBigDecimal("chong_zhi_jin_e"));
            c.setZengSongJinE(rs.getBigDecimal("zeng_song_jin_e"));
            c.setZhiFuFangShi(rs.getString("zhi_fu_fang_shi"));
            c.setCaoZuoRen(rs.getString("cao_zuo_ren"));
            return c;
        }
    };

    private static final RowMapper<XiaoFeiLiuShui> XF = new RowMapper<XiaoFeiLiuShui>() {
        @Override
        public XiaoFeiLiuShui mapRow(ResultSet rs, int hang) throws SQLException {
            XiaoFeiLiuShui x = new XiaoFeiLiuShui();
            x.setId(rs.getInt("id"));
            x.setHuiYuanId(rs.getInt("hui_yuan_id"));
            x.setGongDanHao(rs.getString("gong_dan_hao"));
            x.setXiaoFeiJinE(rs.getBigDecimal("xiao_fei_jin_e"));
            x.setYuEAfter(rs.getBigDecimal("yu_e_after"));
            return x;
        }
    };

    private String whereTiaoJian(String guanJianZi, String dengJi, Integer menDianId,
                                 String zhuangTai, Map<String, Object> canShu) {
        StringBuilder tj = new StringBuilder(" WHERE 1=1 ");
        if (guanJianZi != null) {
            tj.append(" AND (h.ka_hao LIKE :kw OR h.xing_ming LIKE :kw OR h.dian_hua LIKE :kw) ");
            canShu.put("kw", "%" + guanJianZi + "%");
        }
        if (dengJi != null) {
            tj.append(" AND h.deng_ji = :dengJi ");
            canShu.put("dengJi", dengJi);
        }
        if (menDianId != null) {
            tj.append(" AND h.men_dian_id = :menDianId ");
            canShu.put("menDianId", menDianId);
        }
        if (zhuangTai != null) {
            tj.append(" AND h.zhuang_tai = :zhuangTai ");
            canShu.put("zhuangTai", zhuangTai);
        }
        return tj.toString();
    }

    public List<Map<String, Object>> chaXunList(String guanJianZi, String dengJi,
                                                Integer menDianId, String zhuangTai,
                                                int ye, int daXiao) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(guanJianZi, dengJi, menDianId, zhuangTai, canShu);
        canShu.put("zhanWei", (ye - 1) * daXiao);
        canShu.put("daXiao", daXiao);
        String sql = "SELECT h.id, h.ka_hao AS kaHao, h.xing_ming AS xingMing, "
                + "h.dian_hua AS dianHua, h.deng_ji AS dengJi, h.yu_e AS yuE, "
                + "h.lei_ji_chong_zhi AS leiJiChongZhi, h.lei_ji_xiao_fei AS leiJiXiaoFei, "
                + "h.men_dian_id AS menDianId, m.men_dian_ming AS menDianMing, "
                + "h.kai_ka_ri_qi AS kaiKaRiQi, h.zhuang_tai AS zhuangTai "
                + "FROM hui_yuan h LEFT JOIN men_dian m ON h.men_dian_id = m.id "
                + tj + " ORDER BY h.id DESC LIMIT :zhanWei, :daXiao";
        return namedJdb.queryForList(sql, canShu);
    }

    public long chaXunZongShu(String guanJianZi, String dengJi, Integer menDianId,
                              String zhuangTai) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(guanJianZi, dengJi, menDianId, zhuangTai, canShu);
        Long c = namedJdb.queryForObject("SELECT COUNT(*) FROM hui_yuan h " + tj, canShu, Long.class);
        return c == null ? 0 : c;
    }

    public List<Map<String, Object>> chaXunQuanBu(String zhuangTai) {
        StringBuilder sql = new StringBuilder(
                "SELECT id, ka_hao AS kaHao, xing_ming AS xingMing, dian_hua AS dianHua, "
                        + "deng_ji AS dengJi, yu_e AS yuE, men_dian_id AS menDianId "
                        + "FROM hui_yuan WHERE 1=1 ");
        List<Object> args = new ArrayList();
        if (zhuangTai != null) {
            sql.append(" AND zhuang_tai = ? ");
            args.add(zhuangTai);
        }
        sql.append(" ORDER BY id ");
        return jdb.queryForList(sql.toString(), args.toArray());
    }

    public HuiYuan chaXunById(int id) {
        List<HuiYuan> list = jdb.query("SELECT * FROM hui_yuan WHERE id = ?", ZHEN, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public boolean dianHuaCunZai(String dianHua, int exceptId) {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM hui_yuan WHERE dian_hua = ? AND id <> ?",
                Long.class, dianHua, exceptId);
        return c != null && c > 0;
    }

    public boolean kaHaoCunZai(String kaHao) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM hui_yuan WHERE ka_hao = ?",
                Long.class, kaHao);
        return c != null && c > 0;
    }

    public void tianJia(HuiYuan h) {
        String sql = "INSERT INTO hui_yuan (ka_hao, xing_ming, dian_hua, deng_ji, yu_e, "
                + "lei_ji_chong_zhi, lei_ji_xiao_fei, men_dian_id, kai_ka_ri_qi, zhuang_tai) "
                + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        jdb.update(sql, h.getKaHao(), h.getXingMing(), h.getDianHua(), h.getDengJi(),
                h.getYuE(), h.getLeiJiChongZhi(), h.getLeiJiXiaoFei(), h.getMenDianId(),
                h.getKaiKaRiQi() == null ? null : h.getKaiKaRiQi().toString(),
                h.getZhuangTai());
    }

    public void xiuGai(HuiYuan h) {
        String sql = "UPDATE hui_yuan SET xing_ming = ?, dian_hua = ?, deng_ji = ?, "
                + "men_dian_id = ?, kai_ka_ri_qi = ?, zhuang_tai = ? WHERE id = ?";
        jdb.update(sql, h.getXingMing(), h.getDianHua(), h.getDengJi(), h.getMenDianId(),
                h.getKaiKaRiQi() == null ? null : h.getKaiKaRiQi().toString(),
                h.getZhuangTai(), h.getId());
    }

    public void shanChu(int id) {
        jdb.update("DELETE FROM hui_yuan WHERE id = ?", id);
    }

    public void gengXinYuE(int id, java.math.BigDecimal yuE) {
        jdb.update("UPDATE hui_yuan SET yu_e = ? WHERE id = ?", yuE, id);
    }

    public void zengJiaLeiJiChongZhi(int id, java.math.BigDecimal jinE) {
        jdb.update("UPDATE hui_yuan SET lei_ji_chong_zhi = lei_ji_chong_zhi + ? WHERE id = ?",
                jinE, id);
    }

    public void zengJiaLeiJiXiaoFei(int id, java.math.BigDecimal jinE) {
        jdb.update("UPDATE hui_yuan SET lei_ji_xiao_fei = lei_ji_xiao_fei + ? WHERE id = ?",
                jinE, id);
    }

    public void jianLeiJiXiaoFei(int id, java.math.BigDecimal jinE) {
        jdb.update("UPDATE hui_yuan SET lei_ji_xiao_fei = lei_ji_xiao_fei - ? WHERE id = ?",
                jinE, id);
    }

    public void tianJiaChongZhiJiLu(ChongZhiJiLu c) {
        String sql = "INSERT INTO chong_zhi_jilu (hui_yuan_id, chong_zhi_jin_e, "
                + "zeng_song_jin_e, zhi_fu_fang_shi, cao_zuo_ren) VALUES (?, ?, ?, ?, ?)";
        jdb.update(sql, c.getHuiYuanId(), c.getChongZhiJinE(), c.getZengSongJinE(),
                c.getZhiFuFangShi(), c.getCaoZuoRen());
    }

    public List<ChongZhiJiLu> chaXunChongZhiJiLu(int huiYuanId, int ye, int daXiao) {
        String sql = "SELECT * FROM chong_zhi_jilu WHERE hui_yuan_id = ? "
                + "ORDER BY id DESC LIMIT ?, ?";
        return jdb.query(sql, CZ, huiYuanId, (ye - 1) * daXiao, daXiao);
    }

    public long chaXunChongZhiZongShu(int huiYuanId) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM chong_zhi_jilu WHERE hui_yuan_id = ?",
                Long.class, huiYuanId);
        return c == null ? 0 : c;
    }

    public void tianJiaXiaoFeiLiuShui(XiaoFeiLiuShui x) {
        String sql = "INSERT INTO xiao_fei_liu_shui (hui_yuan_id, gong_dan_hao, "
                + "xiao_fei_jin_e, yu_e_after) VALUES (?, ?, ?, ?)";
        jdb.update(sql, x.getHuiYuanId(), x.getGongDanHao(), x.getXiaoFeiJinE(),
                x.getYuEAfter());
    }

    public List<XiaoFeiLiuShui> chaXunXiaoFeiLiuShui(int huiYuanId) {
        String sql = "SELECT * FROM xiao_fei_liu_shui WHERE hui_yuan_id = ? "
                + "ORDER BY id DESC LIMIT 200";
        return jdb.query(sql, XF, huiYuanId);
    }

    public long chaXunGongDanShu(int huiYuanId) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM gong_dan WHERE hui_yuan_id = ?",
                Long.class, huiYuanId);
        return c == null ? 0 : c;
    }

    public long tongJi() {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM hui_yuan", Long.class);
        return c == null ? 0 : c;
    }

    public java.math.BigDecimal chaXunYuEZongE() {
        java.math.BigDecimal v = jdb.queryForObject(
                "SELECT COALESCE(SUM(yu_e), 0) FROM hui_yuan WHERE zhuang_tai = '正常'",
                java.math.BigDecimal.class);
        return v == null ? java.math.BigDecimal.ZERO : v;
    }
}
