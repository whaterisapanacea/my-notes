package meijiequan.service;

import meijiequan.dao.FaXingShiDao;
import meijiequan.dao.GongDanDao;
import meijiequan.dao.HaoCaiDao;
import meijiequan.dao.HuiYuanDao;
import meijiequan.dao.XiangMuDao;
import meijiequan.dao.YuYueDao;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class ShouYeService {

    private final GongDanDao gongDanDao;
    private final YuYueDao yuYueDao;
    private final HaoCaiDao haoCaiDao;
    private final HuiYuanDao huiYuanDao;
    private final FaXingShiDao faXingShiDao;
    private final XiangMuDao xiangMuDao;

    public ShouYeService(GongDanDao gongDanDao, YuYueDao yuYueDao, HaoCaiDao haoCaiDao,
                         HuiYuanDao huiYuanDao, FaXingShiDao faXingShiDao,
                         XiangMuDao xiangMuDao) {
        this.gongDanDao = gongDanDao;
        this.yuYueDao = yuYueDao;
        this.haoCaiDao = haoCaiDao;
        this.huiYuanDao = huiYuanDao;
        this.faXingShiDao = faXingShiDao;
        this.xiangMuDao = xiangMuDao;
    }

    public Map<String, Object> gaiKuang() {
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("jinTianKaiDanShu", gongDanDao.chaXunJinTianKaiDanShu());
        map.put("jinTianShiShou", gongDanDao.chaXunJinTianShiShou());
        map.put("jinTianYuYueShu", yuYueDao.chaXunJinTianYuYueShu());
        map.put("diKuCunShu", haoCaiDao.chaXunDiKuCunShu());
        map.put("huiYuanShu", huiYuanDao.tongJi());
        map.put("faXingShiShu", faXingShiDao.tongJi());
        map.put("xiangMuShu", xiangMuDao.tongJi());
        map.put("jinTianYuYue", yuYueDao.chaXunJinTianYuYue());
        return map;
    }

    // 最近开单的几笔，收银台旁边摆着看
    public List<Map<String, Object>> zuiJinKaiDan(int shuLiang) {
        if (shuLiang < 1 || shuLiang > 50) {
            shuLiang = 8;
        }
        return gongDanDao.chaXunList(null, null, null, null, null, null, null, 1, shuLiang);
    }

    // 储值卡余额总额，日报要写
    public BigDecimal yuEZongE() {
        return huiYuanDao.chaXunYuEZongE();
    }
}
