package meijiequan.common;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class TongYongHuanZhuang {

    public static Map<String, Object> chengGong(String xinXi) {
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("chengGong", true);
        map.put("xinXi", xinXi);
        return map;
    }

    public static Map<String, Object> chengGong(String xinXi, Object shuJu) {
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("chengGong", true);
        map.put("xinXi", xinXi);
        map.put("shuJu", shuJu);
        return map;
    }

    public static Map<String, Object> shiBai(String xinXi) {
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("chengGong", false);
        map.put("xinXi", xinXi);
        return map;
    }

    // 分页结果统一放 rows / zongShu / ye / daXiao / yeShu
    public static Map<String, Object> fenYe(List<?> rows, long zongShu, int ye, int daXiao) {
        Map<String, Object> map = new HashMap<String, Object>();
        map.put("rows", rows);
        map.put("zongShu", zongShu);
        map.put("ye", ye);
        map.put("daXiao", daXiao);
        int yeShu = (int) ((zongShu + daXiao - 1) / daXiao);
        map.put("yeShu", yeShu);
        return map;
    }
}
