package meijiequan.dao;

import meijiequan.common.ShuJuGongJu;
import meijiequan.model.YuYue;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Repository
public class YuYueDao {

    private final JdbcTemplate jdb;
    private final NamedParameterJdbcTemplate namedJdb;

    public YuYueDao(JdbcTemplate jdb, NamedParameterJdbcTemplate namedJdb) {
        this.jdb = jdb;
        this.namedJdb = namedJdb;
    }

    private static final RowMapper<YuYue> ZHEN = new RowMapper<YuYue>() {
        @Override
        public YuYue mapRow(ResultSet rs, int hang) throws SQLException {
            YuYue y = new YuYue();
            y.setId(rs.getInt("id"));
            y.setYuYueHao(rs.getString("yu_yue_hao"));
            y.setGuKeXingMing(rs.getString("gu_ke_xing_ming"));
            y.setGuKeDianHua(rs.getString("gu_ke_dian_hua"));
            y.setMenDianId(rs.getInt("men_dian_id"));
            y.setFaXingShiId(rs.getInt("fa_xing_shi_id"));
            y.setXiangMuId(rs.getObject("xiang_mu_id") == null
                    ? null : rs.getInt("xiang_mu_id"));
            y.setGongWeiHao(rs.getString("gong_wei_hao"));
            y.setYuYueShiJian(ShuJuGongJu.quLocalDateTime(rs.getString("yu_yue_shi_jian")));
            y.setYuJiShiChang(rs.getInt("yu_ji_shi_chang"));
            y.setZhuangTai(rs.getString("zhuang_tai"));
            y.setBeiZhu(rs.getString("bei_zhu"));
            return y;
        }
    };

    private String whereTiaoJian(String kaiShi, String jieShu, Integer menDianId,
                                 Integer faXingShiId, String zhuangTai,
                                 String guanJianZi, Map<String, Object> canShu) {
        StringBuilder tj = new StringBuilder(" WHERE 1=1 ");
        if (kaiShi != null) {
            tj.append(" AND y.yu_yue_shi_jian >= :kaiShi ");
            canShu.put("kaiShi", kaiShi);
        }
        if (jieShu != null) {
            tj.append(" AND y.yu_yue_shi_jian <= :jieShu ");
            canShu.put("jieShu", jieShu);
        }
        if (menDianId != null) {
            tj.append(" AND y.men_dian_id = :menDianId ");
            canShu.put("menDianId", menDianId);
        }
        if (faXingShiId != null) {
            tj.append(" AND y.fa_xing_shi_id = :faXingShiId ");
            canShu.put("faXingShiId", faXingShiId);
        }
        if (zhuangTai != null) {
            tj.append(" AND y.zhuang_tai = :zhuangTai ");
            canShu.put("zhuangTai", zhuangTai);
        }
        if (guanJianZi != null) {
            tj.append(" AND (y.yu_yue_hao LIKE :kw OR y.gu_ke_xing_ming LIKE :kw "
                    + "OR y.gu_ke_dian_hua LIKE :kw) ");
            canShu.put("kw", "%" + guanJianZi + "%");
        }
        return tj.toString();
    }

    public List<Map<String, Object>> chaXunList(String kaiShi, String jieShu, Integer menDianId,
                                                Integer faXingShiId, String zhuangTai,
                                                String guanJianZi, int ye, int daXiao) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, faXingShiId, zhuangTai,
                guanJianZi, canShu);
        canShu.put("zhanWei", (ye - 1) * daXiao);
        canShu.put("daXiao", daXiao);
        String sql = "SELECT y.id, y.yu_yue_hao AS yuYueHao, y.gu_ke_xing_ming AS guKeXingMing, "
                + "y.gu_ke_dian_hua AS guKeDianHua, y.men_dian_id AS menDianId, "
                + "m.men_dian_ming AS menDianMing, y.fa_xing_shi_id AS faXingShiId, "
                + "f.xing_ming AS faXingShiXingMing, y.xiang_mu_id AS xiangMuId, "
                + "x.xiang_mu_ming AS xiangMuMing, y.gong_wei_hao AS gongWeiHao, "
                + "y.yu_yue_shi_jian AS yuYueShiJian, y.yu_ji_shi_chang AS yuJiShiChang, "
                + "y.zhuang_tai AS zhuangTai, y.bei_zhu AS beiZhu "
                + "FROM yu_yue y "
                + "LEFT JOIN men_dian m ON y.men_dian_id = m.id "
                + "LEFT JOIN fa_xing_shi f ON y.fa_xing_shi_id = f.id "
                + "LEFT JOIN xiang_mu x ON y.xiang_mu_id = x.id "
                + tj + " ORDER BY y.yu_yue_shi_jian DESC, y.id DESC LIMIT :zhanWei, :daXiao";
        return namedJdb.queryForList(sql, canShu);
    }

    public long chaXunZongShu(String kaiShi, String jieShu, Integer menDianId,
                              Integer faXingShiId, String zhuangTai, String guanJianZi) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, faXingShiId, zhuangTai,
                guanJianZi, canShu);
        Long c = namedJdb.queryForObject("SELECT COUNT(*) FROM yu_yue y " + tj, canShu, Long.class);
        return c == null ? 0 : c;
    }

    public YuYue chaXunById(int id) {
        List<YuYue> list = jdb.query("SELECT * FROM yu_yue WHERE id = ?", ZHEN, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public boolean yuYueHaoCunZai(String yuYueHao) {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM yu_yue WHERE yu_yue_hao = ?",
                Long.class, yuYueHao);
        return c != null && c > 0;
    }

    // 同一发型师前后半小时内不能重复排
    public List<Map<String, Object>> chaXunPiFanYuYue(int menDianId, int faXingShiId,
                                                      LocalDateTime kaiShi, LocalDateTime jieShu,
                                                      int exceptId) {
        String sql = "SELECT id, yu_yue_hao AS yuYueHao, gu_ke_xing_ming AS guKeXingMing, "
                + "gong_wei_hao AS gongWeiHao, yu_yue_shi_jian AS yuYueShiJian, "
                + "yu_ji_shi_chang AS yuJiShiChang "
                + "FROM yu_yue WHERE men_dian_id = ? AND fa_xing_shi_id = ? "
                + "AND zhuang_tai <> '已取消' AND zhuang_tai <> '已完成' "
                + "AND yu_yue_shi_jian < ? AND datetime(yu_yue_shi_jian, "
                + "'+' || yu_ji_shi_chang || ' minutes') > ? AND id <> ? "
                + "ORDER BY yu_yue_shi_jian";
        return jdb.queryForList(sql, menDianId, faXingShiId, jieShu, kaiShi, exceptId);
    }

    // 同一工位同一时间也只能占一个
    public List<Map<String, Object>> chaXunGongWeiYongYuYue(int menDianId, String gongWeiHao,
                                                            LocalDateTime kaiShi,
                                                            LocalDateTime jieShu, int exceptId) {
        String sql = "SELECT id, yu_yue_hao AS yuYueHao, gu_ke_xing_ming AS guKeXingMing, "
                + "gong_wei_hao AS gongWeiHao, yu_yue_shi_jian AS yuYueShiJian "
                + "FROM yu_yue WHERE men_dian_id = ? AND gong_wei_hao = ? "
                + "AND zhuang_tai <> '已取消' AND zhuang_tai <> '已完成' "
                + "AND yu_yue_shi_jian < ? AND datetime(yu_yue_shi_jian, "
                + "'+' || yu_ji_shi_chang || ' minutes') > ? AND id <> ?";
        return jdb.queryForList(sql, menDianId, gongWeiHao, jieShu, kaiShi, exceptId);
    }

    // 同一天同一个门店的序号
    public int chaXunDangTianXuHao(String yuYueHao) {
        String sql = "SELECT COUNT(*) FROM yu_yue WHERE yu_yue_hao LIKE ?";
        Long c = jdb.queryForObject(sql, Long.class, yuYueHao + "%");
        return c == null ? 0 : c.intValue();
    }

    public void tianJia(YuYue y) {
        String sql = "INSERT INTO yu_yue (yu_yue_hao, gu_ke_xing_ming, gu_ke_dian_hua, "
                + "men_dian_id, fa_xing_shi_id, xiang_mu_id, gong_wei_hao, yu_yue_shi_jian, "
                + "yu_ji_shi_chang, zhuang_tai, bei_zhu) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        jdb.update(sql, y.getYuYueHao(), y.getGuKeXingMing(), y.getGuKeDianHua(),
                y.getMenDianId(), y.getFaXingShiId(), y.getXiangMuId(), y.getGongWeiHao(),
                ShuJuGongJu.paiShiShiJian(y.getYuYueShiJian()), y.getYuJiShiChang(),
                y.getZhuangTai(), y.getBeiZhu());
    }

    public void xiuGai(YuYue y) {
        String sql = "UPDATE yu_yue SET gu_ke_xing_ming = ?, gu_ke_dian_hua = ?, "
                + "men_dian_id = ?, fa_xing_shi_id = ?, xiang_mu_id = ?, gong_wei_hao = ?, "
                + "yu_yue_shi_jian = ?, yu_ji_shi_chang = ?, zhuang_tai = ?, bei_zhu = ? "
                + "WHERE id = ?";
        jdb.update(sql, y.getGuKeXingMing(), y.getGuKeDianHua(), y.getMenDianId(),
                y.getFaXingShiId(), y.getXiangMuId(), y.getGongWeiHao(),
                ShuJuGongJu.paiShiShiJian(y.getYuYueShiJian()), y.getYuJiShiChang(),
                y.getZhuangTai(), y.getBeiZhu(), y.getId());
    }

    public void gaiZhuangTai(int id, String zhuangTai) {
        jdb.update("UPDATE yu_yue SET zhuang_tai = ? WHERE id = ?", zhuangTai, id);
    }

    public void shanChu(int id) {
        jdb.update("DELETE FROM yu_yue WHERE id = ?", id);
    }

    // 首页用：今天还有几个预约
    public long chaXunJinTianYuYueShu() {
        String sql = "SELECT COUNT(*) FROM yu_yue WHERE date(yu_yue_shi_jian) = date('now','localtime') "
                + "AND zhuang_tai IN ('待确认','已确认','已到店')";
        Long c = jdb.queryForObject(sql, Long.class);
        return c == null ? 0 : c;
    }

    public List<Map<String, Object>> chaXunJinTianYuYue() {
        String sql = "SELECT y.yu_yue_hao AS yuYueHao, y.gu_ke_xing_ming AS guKeXingMing, "
                + "f.xing_ming AS faXingShiXingMing, m.men_dian_ming AS menDianMing, "
                + "y.gong_wei_hao AS gongWeiHao, y.yu_yue_shi_jian AS yuYueShiJian, "
                + "y.zhuang_tai AS zhuangTai FROM yu_yue y "
                + "LEFT JOIN fa_xing_shi f ON y.fa_xing_shi_id = f.id "
                + "LEFT JOIN men_dian m ON y.men_dian_id = m.id "
                + "WHERE date(y.yu_yue_shi_jian) = date('now','localtime') "
                + "AND y.zhuang_tai IN ('待确认','已确认','已到店') "
                + "ORDER BY y.yu_yue_shi_jian LIMIT 10";
        return jdb.queryForList(sql);
    }
}
