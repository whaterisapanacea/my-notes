package meijiequan.dao;

import meijiequan.model.XiangMu;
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
public class XiangMuDao {

    private final JdbcTemplate jdb;
    private final NamedParameterJdbcTemplate namedJdb;

    public XiangMuDao(JdbcTemplate jdb, NamedParameterJdbcTemplate namedJdb) {
        this.jdb = jdb;
        this.namedJdb = namedJdb;
    }

    private static final RowMapper<XiangMu> ZHEN = new RowMapper<XiangMu>() {
        @Override
        public XiangMu mapRow(ResultSet rs, int hang) throws SQLException {
            XiangMu x = new XiangMu();
            x.setId(rs.getInt("id"));
            x.setXiangMuBianMa(rs.getString("xiang_mu_bian_ma"));
            x.setXiangMuMing(rs.getString("xiang_mu_ming"));
            x.setFenLei(rs.getString("fen_lei"));
            x.setBiaoZhunJia(rs.getBigDecimal("biao_zhun_jia"));
            x.setHuiYuanJia(rs.getBigDecimal("hui_yuan_jia"));
            x.setShiChang(rs.getInt("shi_chang"));
            x.setHaoCaiChengBen(rs.getBigDecimal("hao_cai_cheng_ben"));
            x.setZhuangTai(rs.getString("zhuang_tai"));
            x.setShuoMing(rs.getString("shuo_ming"));
            return x;
        }
    };

    private String whereTiaoJian(String guanJianZi, String fenLei, String zhuangTai,
                                 Map<String, Object> canShu) {
        StringBuilder tj = new StringBuilder(" WHERE 1=1 ");
        if (guanJianZi != null) {
            tj.append(" AND (x.xiang_mu_ming LIKE :kw OR x.xiang_mu_bian_ma LIKE :kw) ");
            canShu.put("kw", "%" + guanJianZi + "%");
        }
        if (fenLei != null) {
            tj.append(" AND x.fen_lei = :fenLei ");
            canShu.put("fenLei", fenLei);
        }
        if (zhuangTai != null) {
            tj.append(" AND x.zhuang_tai = :zhuangTai ");
            canShu.put("zhuangTai", zhuangTai);
        }
        return tj.toString();
    }

    public List<Map<String, Object>> chaXunList(String guanJianZi, String fenLei,
                                                String zhuangTai, int ye, int daXiao) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(guanJianZi, fenLei, zhuangTai, canShu);
        canShu.put("zhanWei", (ye - 1) * daXiao);
        canShu.put("daXiao", daXiao);
        String sql = "SELECT x.id, x.xiang_mu_bian_ma AS xiangMuBianMa, "
                + "x.xiang_mu_ming AS xiangMuMing, x.fen_lei AS fenLei, "
                + "x.biao_zhun_jia AS biaoZhunJia, x.hui_yuan_jia AS huiYuanJia, "
                + "x.shi_chang AS shiChang, x.hao_cai_cheng_ben AS haoCaiChengBen, "
                + "x.zhuang_tai AS zhuangTai, x.shuo_ming AS shuoMing "
                + "FROM xiang_mu x " + tj
                + " ORDER BY x.id DESC LIMIT :zhanWei, :daXiao";
        return namedJdb.queryForList(sql, canShu);
    }

    public long chaXunZongShu(String guanJianZi, String fenLei, String zhuangTai) {
        Map<String, Object> canShu = new HashMap<String, Object>();
        String tj = whereTiaoJian(guanJianZi, fenLei, zhuangTai, canShu);
        Long c = namedJdb.queryForObject("SELECT COUNT(*) FROM xiang_mu x " + tj, canShu, Long.class);
        return c == null ? 0 : c;
    }

    // 开单选项目用，只给上架的
    public List<Map<String, Object>> chaXunShangJia() {
        String sql = "SELECT id, xiang_mu_bian_ma AS xiangMuBianMa, "
                + "xiang_mu_ming AS xiangMuMing, fen_lei AS fenLei, "
                + "biao_zhun_jia AS biaoZhunJia, hui_yuan_jia AS huiYuanJia, "
                + "shi_chang AS shiChang, hao_cai_cheng_ben AS haoCaiChengBen "
                + "FROM xiang_mu WHERE zhuang_tai = '上架' ORDER BY fen_lei, id";
        return jdb.queryForList(sql);
    }

    public List<Map<String, Object>> chaXunQuanBu(String zhuangTai) {
        StringBuilder sql = new StringBuilder(
                "SELECT id, xiang_mu_bian_ma AS xiangMuBianMa, xiang_mu_ming AS xiangMuMing, "
                        + "fen_lei AS fenLei, biao_zhun_jia AS biaoZhunJia, "
                        + "hui_yuan_jia AS huiYuanJia, shi_chang AS shiChang, "
                        + "zhuang_tai AS zhuangTai FROM xiang_mu WHERE 1=1 ");
        List<Object> args = new ArrayList();
        if (zhuangTai != null) {
            sql.append(" AND zhuang_tai = ? ");
            args.add(zhuangTai);
        }
        sql.append(" ORDER BY fen_lei, id ");
        return jdb.queryForList(sql.toString(), args.toArray());
    }

    public XiangMu chaXunById(int id) {
        List<XiangMu> list = jdb.query("SELECT * FROM xiang_mu WHERE id = ?", ZHEN, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    // 开单的时候要拿到当前价和上下架状态
    public Map<String, Object> chaXunKaiDanYong(int id) {
        String sql = "SELECT id, xiang_mu_bian_ma AS xiangMuBianMa, "
                + "xiang_mu_ming AS xiangMuMing, fen_lei AS fenLei, "
                + "biao_zhun_jia AS biaoZhunJia, hui_yuan_jia AS huiYuanJia, "
                + "shi_chang AS shiChang, hao_cai_cheng_ben AS haoCaiChengBen, "
                + "zhuang_tai AS zhuangTai FROM xiang_mu WHERE id = ?";
        List<Map<String, Object>> list = jdb.queryForList(sql, id);
        if (list.isEmpty()) {
            return null;
        }
        return list.get(0);
    }

    public boolean bianMaCunZai(String bianMa, int exceptId) {        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM xiang_mu WHERE xiang_mu_bian_ma = ? AND id <> ?",
                Long.class, bianMa, exceptId);
        return c != null && c > 0;
    }

    public boolean mingChengCunZai(String mingCheng, int exceptId) {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM xiang_mu WHERE xiang_mu_ming = ? AND id <> ?",
                Long.class, mingCheng, exceptId);
        return c != null && c > 0;
    }

    public void tianJia(XiangMu x) {
        String sql = "INSERT INTO xiang_mu (xiang_mu_bian_ma, xiang_mu_ming, fen_lei, "
                + "biao_zhun_jia, hui_yuan_jia, shi_chang, hao_cai_cheng_ben, zhuang_tai, "
                + "shuo_ming) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)";
        jdb.update(sql, x.getXiangMuBianMa(), x.getXiangMuMing(), x.getFenLei(),
                x.getBiaoZhunJia(), x.getHuiYuanJia(), x.getShiChang(),
                x.getHaoCaiChengBen(), x.getZhuangTai(), x.getShuoMing());
    }

    public void xiuGai(XiangMu x) {
        String sql = "UPDATE xiang_mu SET xiang_mu_bian_ma = ?, xiang_mu_ming = ?, "
                + "fen_lei = ?, biao_zhun_jia = ?, hui_yuan_jia = ?, shi_chang = ?, "
                + "hao_cai_cheng_ben = ?, zhuang_tai = ?, shuo_ming = ? WHERE id = ?";
        jdb.update(sql, x.getXiangMuBianMa(), x.getXiangMuMing(), x.getFenLei(),
                x.getBiaoZhunJia(), x.getHuiYuanJia(), x.getShiChang(),
                x.getHaoCaiChengBen(), x.getZhuangTai(), x.getShuoMing(), x.getId());
    }

    public void shanChu(int id) {
        jdb.update("DELETE FROM xiang_mu WHERE id = ?", id);
    }

    // 已经被工单用过的项目删不掉，只能下架
    public long chaXunGongDanYongLiang(int xiangMuId) {
        Long c = jdb.queryForObject(
                "SELECT COUNT(*) FROM gong_dan_xiang_mu WHERE xiang_mu_id = ?",
                Long.class, xiangMuId);
        return c == null ? 0 : c;
    }

    public List<String> chaXunFenLei() {
        return jdb.queryForList("SELECT DISTINCT fen_lei FROM xiang_mu ORDER BY fen_lei",
                String.class);
    }

    public long tongJi() {
        Long c = jdb.queryForObject("SELECT COUNT(*) FROM xiang_mu", Long.class);
        return c == null ? 0 : c;
    }
}
