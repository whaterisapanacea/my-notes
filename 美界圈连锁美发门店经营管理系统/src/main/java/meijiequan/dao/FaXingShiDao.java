package meijiequan.dao;

import meijiequan.common.ShuJuGongJu;
import meijiequan.model.FaXingShi;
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
public class FaXingShiDao {

    private final JdbcTemplate jdb;
    private final NamedParameterJdbcTemplate namedJdb;

    public FaXingShiDao(JdbcTemplate jdb, NamedParameterJdbcTemplate namedJdb) {
        this.jdb = jdb;
        this.namedJdb = namedJdb;
    }

    private static final RowMapper<FaXingShi> ZHEN = new RowMapper<FaXingShi>() {
        @Override
        public FaXingShi mapRow(ResultSet rs, int hang) throws SQLException {
            FaXingShi x = new FaXingShi();
            x.setId(rs.getInt("id"));
            x.setGongHao(rs.getString("gong_hao"));
            x.setXingMing(rs.getString("xing_ming"));
            x.setDianHua(rs.getString("dian_hua"));
            x.setZhiJi(rs.getString("zhi_ji"));
            x.setShanChang(rs.getString("shan_chang"));
            x.setMenDianId(rs.getInt("men_dian_id"));
            x.setTiCheng(rs.getBigDecimal("ti_cheng"));
            x.setRuZhiRiQi(ShuJuGongJu.quLocalDate(rs.getString("ru_zhi_ri_qi")));
            x.setZhuangTai(rs.getString("zhuang_tai"));
            x.setBeiZhu(rs.getString("bei_zhu"));
            return x;
        }
    };

    private String whereTiaoJian(String guanJianZi, Integer menDianId,
                                 String zhiJi, String zhuangTai, Map<String, Object> canShu) {
        StringBuilder tj = new StringBuilder(" WHERE 1=1 ");
        if (guanJianZi != null) {
            tj.append(" AND (f.xing_ming LIKE :kw OR f.gong_hao LIKE :kw OR f.dian_hua LIKE :kw) ");
            canShu.put("kw", "%" + guanJianZi + "%");
        }
        if (menDianId != null) {
            tj.append(" AND f.men_dian_id = :menDianId ");
            canShu.put("menDianId", menDianId);
        }
        if (zhiJi != null) {
            tj.append(" AND f.zhi_ji = :zhiJi ");
            canShu.put("zhiJi", zhiJi);
        }
        if (zhuangTai != null) {
            tj.append(" AND f.zhuang_tai = :zhuangTai ");
            canShu.put("zhuangTai", zhuangTai);
        }
        return tj.toString();
    }

    public List<Map<String, Object>> chaXunList(String guanJianZi, Integer menDianId,
                                                String zhiJi, String zhuangTai,
                                                int ye, int daXiao) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(guanJianZi, menDianId, zhiJi, zhuangTai, canShu);
        canShu.put("zhanWei", (ye - 1) * daXiao);
        canShu.put("daXiao", daXiao);
        String sql = "SELECT f.id, f.gong_hao AS gongHao, f.xing_ming AS xingMing, "
                + "f.dian_hua AS dianHua, f.zhi_ji AS zhiJi, f.shan_chang AS shanChang, "
                + "f.men_dian_id AS menDianId, m.men_dian_ming AS menDianMing, "
                + "f.ti_cheng AS tiCheng, f.ru_zhi_ri_qi AS ruZhiRiQi, "
                + "f.zhuang_tai AS zhuangTai, f.bei_zhu AS beiZhu "
                + "FROM fa_xing_shi f LEFT JOIN men_dian m ON f.men_dian_id = m.id "
                + tj + " ORDER BY f.id DESC LIMIT :zhanWei, :daXiao";
        return namedJdb.queryForList(sql, canShu);
    }

    public long chaXunZongShu(String guanJianZi, Integer menDianId,
                              String zhiJi, String zhuangTai) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(guanJianZi, menDianId, zhiJi, zhuangTai, canShu);
        String sql = "SELECT COUNT(*) FROM fa_xing_shi f " + tj;
        Long c = namedJdb.queryForObject(sql, canShu, Long.class);
        return c == null ? 0 : c;
    }

    // 下拉框用的精简列表
    public List<Map<String, Object>> chaXunQuanBu(Integer menDianId, String zhuangTai) {
        StringBuilder sql = new StringBuilder(
                "SELECT id, gong_hao AS gongHao, xing_ming AS xingMing, zhi_ji AS zhiJi, "
                        + "ti_cheng AS tiCheng, men_dian_id AS menDianId "
                        + "FROM fa_xing_shi WHERE 1=1 ");
        List<Object> args = new ArrayList<Object>();
        if (menDianId != null) {
            sql.append(" AND men_dian_id = ? ");
            args.add(menDianId);
        }
        if (zhuangTai != null) {
            sql.append(" AND zhuang_tai = ? ");
            args.add(zhuangTai);
        }
        sql.append(" ORDER BY id ");
        return jdb.queryForList(sql.toString(), args.toArray());
    }

    public FaXingShi chaXunById(int id) {
        List<FaXingShi> list = jdb.query(
                "SELECT * FROM fa_xing_shi WHERE id = ?", ZHEN, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public boolean gongHaoCunZai(String gongHao, int exceptId) {
        String sql = "SELECT COUNT(*) FROM fa_xing_shi WHERE gong_hao = ? AND id <> ?";
        Long c = jdb.queryForObject(sql, Long.class, gongHao, exceptId);
        return c != null && c > 0;
    }

    public boolean dianHuaCunZai(String dianHua, int exceptId) {
        String sql = "SELECT COUNT(*) FROM fa_xing_shi WHERE dian_hua = ? AND id <> ?";
        Long c = jdb.queryForObject(sql, Long.class, dianHua, exceptId);
        return c != null && c > 0;
    }

    public void tianJia(FaXingShi x) {
        String sql = "INSERT INTO fa_xing_shi (gong_hao, xing_ming, dian_hua, zhi_ji, "
                + "shan_chang, men_dian_id, ti_cheng, ru_zhi_ri_qi, zhuang_tai, bei_zhu) "
                + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        jdb.update(sql, x.getGongHao(), x.getXingMing(), x.getDianHua(), x.getZhiJi(),
                x.getShanChang(), x.getMenDianId(), x.getTiCheng(),
                x.getRuZhiRiQi() == null ? null : x.getRuZhiRiQi().toString(),
                x.getZhuangTai(), x.getBeiZhu());
    }

    public void xiuGai(FaXingShi x) {
        String sql = "UPDATE fa_xing_shi SET gong_hao = ?, xing_ming = ?, dian_hua = ?, "
                + "zhi_ji = ?, shan_chang = ?, men_dian_id = ?, ti_cheng = ?, "
                + "ru_zhi_ri_qi = ?, zhuang_tai = ?, bei_zhu = ? WHERE id = ?";
        jdb.update(sql, x.getGongHao(), x.getXingMing(), x.getDianHua(), x.getZhiJi(),
                x.getShanChang(), x.getMenDianId(), x.getTiCheng(),
                x.getRuZhiRiQi() == null ? null : x.getRuZhiRiQi().toString(),
                x.getZhuangTai(), x.getBeiZhu(), x.getId());
    }

    public void shanChu(int id) {
        jdb.update("DELETE FROM fa_xing_shi WHERE id = ?", id);
    }

    // 还有没销掉的预约占着人，不能删
    public long chaXianWeiWanChengYuYue(int faXingShiId) {
        String sql = "SELECT COUNT(*) FROM yu_yue WHERE fa_xing_shi_id = ? "
                + "AND zhuang_tai IN ('待确认','已确认','已到店')";
        Long c = jdb.queryForObject(sql, Long.class, faXingShiId);
        return c == null ? 0 : c;
    }

    public long chaXianWeiWanChengGongDan(int faXingShiId) {
        String sql = "SELECT COUNT(*) FROM gong_dan WHERE fa_xing_shi_id = ? "
                + "AND zhuang_tai = '已收款'";
        Long c = jdb.queryForObject(sql, Long.class, faXingShiId);
        return c == null ? 0 : c;
    }

    public long tongJi() {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM fa_xing_shi", Long.class);
        return c == null ? 0 : c;
    }
}
