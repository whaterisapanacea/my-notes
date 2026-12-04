package meijiequan.dao;

import meijiequan.model.HaoCai;
import meijiequan.model.HaoCaiLiuShui;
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
import java.sql.Timestamp;
import java.sql.Types;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Repository
public class HaoCaiDao {

    private final JdbcTemplate jdb;
    private final NamedParameterJdbcTemplate namedJdb;

    public HaoCaiDao(JdbcTemplate jdb, NamedParameterJdbcTemplate namedJdb) {
        this.jdb = jdb;
        this.namedJdb = namedJdb;
    }

    private static final RowMapper<HaoCai> ZHEN = new RowMapper<HaoCai>() {
        @Override
        public HaoCai mapRow(ResultSet rs, int hang) throws SQLException {
            HaoCai h = new HaoCai();
            h.setId(rs.getInt("id"));
            h.setHaoCaiBianMa(rs.getString("hao_cai_bian_ma"));
            h.setMingCheng(rs.getString("ming_cheng"));
            h.setFenLei(rs.getString("fen_lei"));
            h.setDanWei(rs.getString("dan_wei"));
            h.setKuCun(rs.getInt("ku_cun"));
            h.setAnQuanKuCun(rs.getInt("an_quan_ku_cun"));
            h.setJinJia(rs.getBigDecimal("jin_jia"));
            h.setGongYingShang(rs.getString("gong_ying_shang"));
            h.setMenDianId(rs.getInt("men_dian_id"));
            h.setZhuangTai(rs.getString("zhuang_tai"));
            return h;
        }
    };

    private static final RowMapper<HaoCaiLiuShui> LS = new RowMapper<HaoCaiLiuShui>() {
        @Override
        public HaoCaiLiuShui mapRow(ResultSet rs, int hang) throws SQLException {
            HaoCaiLiuShui l = new HaoCaiLiuShui();
            l.setId(rs.getInt("id"));
            l.setHaoCaiId(rs.getInt("hao_cai_id"));
            l.setLeiXing(rs.getString("lei_xing"));
            l.setShuLiang(rs.getInt("shu_liang"));
            l.setQianKuCun(rs.getInt("qian_ku_cun"));
            l.setHouKuCun(rs.getInt("hou_ku_cun"));
            l.setGuanLianGongDan(rs.getString("guan_lian_gong_dan"));
            l.setCaoZuoRen(rs.getString("cao_zuo_ren"));
            return l;
        }
    };

    private String whereTiaoJian(String guanJianZi, String fenLei, Integer menDianId,
                                 String zhuangTai, boolean diKuCun,
                                 Map<String, Object> canShu) {
        StringBuilder tj = new StringBuilder(" WHERE 1=1 ");
        if (guanJianZi != null) {
            tj.append(" AND (h.ming_cheng LIKE :kw OR h.hao_cai_bian_ma LIKE :kw "
                    + "OR h.gong_ying_shang LIKE :kw) ");
            canShu.put("kw", "%" + guanJianZi + "%");
        }
        if (fenLei != null) {
            tj.append(" AND h.fen_lei = :fenLei ");
            canShu.put("fenLei", fenLei);
        }
        if (menDianId != null) {
            tj.append(" AND h.men_dian_id = :menDianId ");
            canShu.put("menDianId", menDianId);
        }
        if (zhuangTai != null) {
            tj.append(" AND h.zhuang_tai = :zhuangTai ");
            canShu.put("zhuangTai", zhuangTai);
        }
        if (diKuCun) {
            tj.append(" AND h.ku_cun <= h.an_quan_ku_cun ");
        }
        return tj.toString();
    }

    public List<Map<String, Object>> chaXunList(String guanJianZi, String fenLei,
                                                Integer menDianId, String zhuangTai,
                                                boolean diKuCun, int ye, int daXiao) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(guanJianZi, fenLei, menDianId, zhuangTai, diKuCun, canShu);
        canShu.put("zhanWei", (ye - 1) * daXiao);
        canShu.put("daXiao", daXiao);
        String sql = "SELECT h.id, h.hao_cai_bian_ma AS haoCaiBianMa, h.ming_cheng AS mingCheng, "
                + "h.fen_lei AS fenLei, h.dan_wei AS danWei, h.ku_cun AS kuCun, "
                + "h.an_quan_ku_cun AS anQuanKuCun, h.jin_jia AS jinJia, "
                + "h.gong_ying_shang AS gongYingShang, h.men_dian_id AS menDianId, "
                + "m.men_dian_ming AS menDianMing, h.zhuang_tai AS zhuangTai "
                + "FROM hao_cai h LEFT JOIN men_dian m ON h.men_dian_id = m.id "
                + tj + " ORDER BY h.id DESC LIMIT :zhanWei, :daXiao";
        return namedJdb.queryForList(sql, canShu);
    }

    public long chaXunZongShu(String guanJianZi, String fenLei, Integer menDianId,
                              String zhuangTai, boolean diKuCun) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(guanJianZi, fenLei, menDianId, zhuangTai, diKuCun, canShu);
        Long c = namedJdb.queryForObject("SELECT COUNT(*) FROM hao_cai h " + tj, canShu, Long.class);
        return c == null ? 0 : c;
    }

    public List<Map<String, Object>> chaXunQuanBu(Integer menDianId, String zhuangTai) {
        StringBuilder sql = new StringBuilder(
                "SELECT h.id, h.hao_cai_bian_ma AS haoCaiBianMa, h.ming_cheng AS mingCheng, "
                        + "h.fen_lei AS fenLei, h.dan_wei AS danWei, h.ku_cun AS kuCun, "
                        + "h.an_quan_ku_cun AS anQuanKuCun, h.jin_jia AS jinJia, "
                        + "h.men_dian_id AS menDianId FROM hao_cai h WHERE 1=1 ");
        List<Object> args = new ArrayList<Object>();
        if (menDianId != null) {
            sql.append(" AND h.men_dian_id = ? ");
            args.add(menDianId);
        }
        if (zhuangTai != null) {
            sql.append(" AND h.zhuang_tai = ? ");
            args.add(zhuangTai);
        }
        sql.append(" ORDER BY h.fen_lei, h.id ");
        return jdb.queryForList(sql.toString(), args.toArray());
    }

    public HaoCai chaXunById(int id) {
        List<HaoCai> list = jdb.query("SELECT * FROM hao_cai WHERE id = ?", ZHEN, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public boolean bianMaCunZai(String bianMa, int exceptId) {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM hao_cai WHERE hao_cai_bian_ma = ? AND id <> ?",
                Long.class, bianMa, exceptId);
        return c != null && c > 0;
    }

    // 插完把自增主键回填到实体上，后面写流水要用
    public void tianJia(HaoCai h) {
        String sql = "INSERT INTO hao_cai (hao_cai_bian_ma, ming_cheng, fen_lei, dan_wei, "
                + "ku_cun, an_quan_ku_cun, jin_jia, gong_ying_shang, men_dian_id, zhuang_tai) "
                + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        GeneratedKeyHolder key = new GeneratedKeyHolder();
        jdb.update(con -> {
            PreparedStatement ps = con.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS);
            ps.setString(1, h.getHaoCaiBianMa());
            ps.setString(2, h.getMingCheng());
            ps.setString(3, h.getFenLei());
            ps.setString(4, h.getDanWei());
            ps.setInt(5, h.getKuCun() == null ? 0 : h.getKuCun());
            ps.setInt(6, h.getAnQuanKuCun() == null ? 0 : h.getAnQuanKuCun());
            ps.setBigDecimal(7, h.getJinJia());
            ps.setString(8, h.getGongYingShang());
            ps.setInt(9, h.getMenDianId());
            ps.setString(10, h.getZhuangTai());
            return ps;
        }, key);
        Number keyZhi = key.getKey();
        if (keyZhi != null) {
            h.setId(keyZhi.intValue());
        }
    }

    public void xiuGai(HaoCai h) {
        String sql = "UPDATE hao_cai SET hao_cai_bian_ma = ?, ming_cheng = ?, fen_lei = ?, "
                + "dan_wei = ?, an_quan_ku_cun = ?, jin_jia = ?, gong_ying_shang = ?, "
                + "men_dian_id = ?, zhuang_tai = ? WHERE id = ?";
        jdb.update(sql, h.getHaoCaiBianMa(), h.getMingCheng(), h.getFenLei(), h.getDanWei(),
                h.getAnQuanKuCun(), h.getJinJia(), h.getGongYingShang(), h.getMenDianId(),
                h.getZhuangTai(), h.getId());
    }

    public void shanChu(int id) {
        jdb.update("DELETE FROM hao_cai WHERE id = ?", id);
    }

    public void gengXinKuCun(int id, int kuCun) {
        jdb.update("UPDATE hao_cai SET ku_cun = ? WHERE id = ?", kuCun, id);
    }

    public void tianJiaLiuShui(HaoCaiLiuShui l) {
        String sql = "INSERT INTO hao_cai_liu_shui (hao_cai_id, lei_xing, shu_liang, "
                + "qian_ku_cun, hou_ku_cun, guan_lian_gong_dan, cao_zuo_ren) "
                + "VALUES (?, ?, ?, ?, ?, ?, ?)";
        jdb.update(sql, l.getHaoCaiId(), l.getLeiXing(), l.getShuLiang(), l.getQianKuCun(),
                l.getHouKuCun(), l.getGuanLianGongDan(), l.getCaoZuoRen());
    }

    public List<HaoCaiLiuShui> chaXunLiuShui(Integer haoCaiId, int ye, int daXiao) {
        StringBuilder sql = new StringBuilder(
                "SELECT l.* FROM hao_cai_liu_shui l LEFT JOIN hao_cai h ON l.hao_cai_id = h.id "
                        + "WHERE 1=1 ");
        List<Object> args = new ArrayList<Object>();
        if (haoCaiId != null) {
            sql.append(" AND l.hao_cai_id = ? ");
            args.add(haoCaiId);
        }
        sql.append(" ORDER BY l.id DESC LIMIT ?, ? ");
        args.add((ye - 1) * daXiao);
        args.add(daXiao);
        return jdb.query(sql.toString(), LS, args.toArray());
    }

    public long chaXunLiuShuiZongShu(Integer haoCaiId) {
        if (haoCaiId != null) {
            Long c = jdb.queryForObject(
                    "SELECT COUNT(*) FROM hao_cai_liu_shui WHERE hao_cai_id = ?",
                    Long.class, haoCaiId);
            return c == null ? 0 : c;
        }
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM hao_cai_liu_shui", Long.class);
        return c == null ? 0 : c;
    }

    public long chaXunLiuShuiShu(int haoCaiId) {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM hao_cai_liu_shui WHERE hao_cai_id = ?",
                Long.class, haoCaiId);
        return c == null ? 0 : c;
    }

    public long chaXunDiKuCunShu() {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM hao_cai WHERE ku_cun <= an_quan_ku_cun", Long.class);
        return c == null ? 0 : c;
    }

    public List<String> chaXunFenLei() {
        return jdb.queryForList("SELECT DISTINCT fen_lei FROM hao_cai ORDER BY fen_lei",
                String.class);
    }
}
