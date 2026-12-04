package meijiequan.dao;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Repository
public class YingShouDao {

    private final JdbcTemplate jdb;
    private final NamedParameterJdbcTemplate namedJdb;

    public YingShouDao(JdbcTemplate jdb, NamedParameterJdbcTemplate namedJdb) {
        this.jdb = jdb;
        this.namedJdb = namedJdb;
    }

    private String whereTiaoJian(String kaiShi, String jieShu, Integer menDianId,
                                 Map<String, Object> canShu) {
        StringBuilder tj = new StringBuilder(" WHERE g.zhuang_tai = '已收款' ");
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
        return tj.toString();
    }

    // 汇总卡片：开单数、实收、项目收入、耗材成本
    public Map<String, Object> chaXunZongHe(String kaiShi, String jieShu, Integer menDianId) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, canShu);
        String sql = "SELECT COUNT(*) AS kaiDanShu, COALESCE(SUM(g.shi_shou), 0) AS shiShouHeJi, "
                + "COALESCE(SUM(g.ying_shou), 0) AS yingShouHeJi, "
                + "COALESCE(SUM(g.yuan_jia_he_ji), 0) AS yuanJiaHeJi "
                + "FROM gong_dan g " + tj;
        Map<String, Object> row = namedJdb.queryForMap(sql, canShu);

        // 耗材成本要按明细算，主单里没这个数
        String hcSql = "SELECT COALESCE(SUM(gh.jin_e), 0) FROM gong_dan_hao_cai gh "
                + "JOIN gong_dan g ON gh.gong_dan_id = g.id " + tj;
        row.put("haoCaiChengBen", chaXunDanWei(hcSql, canShu));

        // 退单单独算，不算营收
        String tdSql = "SELECT COUNT(*) FROM gong_dan g WHERE g.zhuang_tai = '已退单' ";
        Map<String, Object> tdCanShu = new HashMap<String, Object>();
        if (kaiShi != null) {
            tdSql = tdSql + " AND g.kai_dan_shi_jian >= :kaiShi ";
            tdCanShu.put("kaiShi", kaiShi);
        }
        if (jieShu != null) {
            tdSql = tdSql + " AND g.kai_dan_shi_jian <= :jieShu ";
            tdCanShu.put("jieShu", jieShu);
        }
        if (menDianId != null) {
            tdSql = tdSql + " AND g.men_dian_id = :menDianId ";
            tdCanShu.put("menDianId", menDianId);
        }
        Long td = namedJdb.queryForObject(tdSql, tdCanShu, Long.class);
        row.put("tuiDanShu", td == null ? 0 : td);

        // 储值充值额
        String czSql = "SELECT COALESCE(SUM(chong_zhi_jin_e), 0) FROM chong_zhi_jilu WHERE 1=1 ";
        Map<String, Object> czCanShu = new HashMap<String, Object>();
        if (kaiShi != null) {
            czSql = czSql + " AND chuang_jian_shi_jian >= :kaiShi ";
            czCanShu.put("kaiShi", kaiShi);
        }
        if (jieShu != null) {
            czSql = czSql + " AND chuang_jian_shi_jian <= :jieShu ";
            czCanShu.put("jieShu", jieShu);
        }
        row.put("chongZhiHeJi", chaXunDanWei(czSql, czCanShu));
        return row;
    }

    private java.math.BigDecimal chaXunDanWei(String sql, Map<String, Object> canShu) {
        java.math.BigDecimal v = namedJdb.queryForObject(sql, canShu, java.math.BigDecimal.class);
        return v == null ? java.math.BigDecimal.ZERO : v;
    }

    // 按门店汇总
    public List<Map<String, Object>> chaXunMenDian(String kaiShi, String jieShu,
                                                  Integer menDianId) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, canShu);
        String sql = "SELECT m.id AS menDianId, m.men_dian_ming AS menDianMing, "
                + "COUNT(g.id) AS kaiDanShu, COALESCE(SUM(g.shi_shou), 0) AS shiShouHeJi, "
                + "COALESCE(SUM(g.ying_shou), 0) AS yingShouHeJi, "
                + "COALESCE(SUM(g.yuan_jia_he_ji), 0) AS yuanJiaHeJi "
                + "FROM gong_dan g JOIN men_dian m ON g.men_dian_id = m.id " + tj
                + " GROUP BY m.id, m.men_dian_ming ORDER BY shiShouHeJi DESC";
        return namedJdb.queryForList(sql, canShu);
    }

    // 按项目分类汇总
    public List<Map<String, Object>> chaXunXiangMu(String kaiShi, String jieShu,
                                                  Integer menDianId) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, canShu);
        String sql = "SELECT x.fen_lei AS fenLei, COUNT(DISTINCT g.id) AS kaiDanShu, "
                + "COALESCE(SUM(gx.jin_e), 0) AS jinEHeJi, "
                + "COALESCE(SUM(gx.shu_liang), 0) AS shuLiangHeJi "
                + "FROM gong_dan g JOIN gong_dan_xiang_mu gx ON gx.gong_dan_id = g.id "
                + "LEFT JOIN xiang_mu x ON gx.xiang_mu_id = x.id " + tj
                + " GROUP BY x.fen_lei ORDER BY jinEHeJi DESC";
        return namedJdb.queryForList(sql, canShu);
    }

    // 发型师业绩
    public List<Map<String, Object>> chaXunFaXingShi(String kaiShi, String jieShu,
                                                     Integer menDianId) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, canShu);
        String sql = "SELECT f.id AS faXingShiId, f.xing_ming AS xingMing, "
                + "f.zhi_ji AS zhiJi, m.men_dian_ming AS menDianMing, "
                + "COUNT(g.id) AS kaiDanShu, COALESCE(SUM(g.shi_shou), 0) AS shiShouHeJi, "
                + "COALESCE(SUM(g.ying_shou), 0) AS yingShouHeJi, "
                + "COALESCE(SUM(g.ying_shou * f.ti_cheng / 100), 0) AS tiChengHeJi "
                + "FROM gong_dan g JOIN fa_xing_shi f ON g.fa_xing_shi_id = f.id "
                + "LEFT JOIN men_dian m ON f.men_dian_id = m.id " + tj
                + " GROUP BY f.id, f.xing_ming, f.zhi_ji, m.men_dian_ming "
                + " ORDER BY tiChengHeJi DESC";
        return namedJdb.queryForList(sql, canShu);
    }

    // 按天的实收趋势
    public List<Map<String, Object>> chaXunQuZhou(String kaiShi, String jieShu,
                                                 Integer menDianId) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, canShu);
        String sql = "SELECT DATE(g.kai_dan_shi_jian) AS riQi, COUNT(*) AS kaiDanShu, "
                + "COALESCE(SUM(g.shi_shou), 0) AS shiShouHeJi "
                + "FROM gong_dan g " + tj + " GROUP BY DATE(g.kai_dan_shi_jian) "
                + "ORDER BY riQi";
        return namedJdb.queryForList(sql, canShu);
    }

    // 支付方式占比
    public List<Map<String, Object>> chaXunZhiFuFangShi(String kaiShi, String jieShu,
                                                        Integer menDianId) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(kaiShi, jieShu, menDianId, canShu);
        String sql = "SELECT g.zhi_fu_fang_shi AS zhiFuFangShi, COUNT(*) AS kaiDanShu, "
                + "COALESCE(SUM(g.shi_shou), 0) AS shiShouHeJi FROM gong_dan g " + tj
                + " GROUP BY g.zhi_fu_fang_shi ORDER BY shiShouHeJi DESC";
        return namedJdb.queryForList(sql, canShu);
    }
}
