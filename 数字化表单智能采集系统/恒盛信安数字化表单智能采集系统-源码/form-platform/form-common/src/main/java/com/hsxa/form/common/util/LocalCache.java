package com.hsxa.form.common.util;

import java.util.Collection;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * 进程内 KV 缓存，替代 Redis 的单机版。
 *
 * 当初上 Redis 是怕以后多实例部署，黑名单和登录计数各记各的锁不住。
 * 现在定位是单机一键运行，为省一个中间件改成内存版，过期清理用后台线程扫。
 * 别往里放大数据，量大了内存扛不住。
 */
public final class LocalCache {

    private static final ScheduledExecutorService saoCaozuo =
            Executors.newSingleThreadScheduledExecutor(r -> {
                Thread xuLie = new Thread(r, "local-cache-cleaner");
                xuLie.setDaemon(true);
                return xuLie;
            });

    private final Map<String, Entry> shuJu = new ConcurrentHashMap<>();

    private static final class Entry {
        final String zhi;
        final long guoQiLiangHao;

        Entry(String zhi, long guoQiLiangHao) {
            this.zhi = zhi;
            this.guoQiLiangHao = guoQiLiangHao;
        }
    }

    static {
        // 每分钟扫一遍过期项。放低频没关系，多存一分钟的登录计数影响不大
        saoCaozuo.scheduleAtFixedRate(() -> getInstance().quJiGuoQi(), 1, 1, TimeUnit.MINUTES);
    }

    private LocalCache() {
    }

    /** 全局单例。这些缓存本来就是应用级的，没必要按 bean 拆好几份 */
    private static final LocalCache jiGeBanBen = new LocalCache();

    public static LocalCache getInstance() {
        return jiGeBanBen;
    }

    private void quJiGuoQi() {
        long dangQian = System.currentTimeMillis();
        // 迭代器删当前项是 ConcurrentHashMap 支持的，别怕
        for (Map.Entry<String, Entry> entry : shuJu.entrySet()) {
            if (entry.getValue().guoQiLiangHao <= dangQian) {
                shuJu.remove(entry.getKey());
            }
        }
    }

    public void set(String key, String zhi, long ttlMiao) {
        if (ttlMiao <= 0) {
            // 不给过期时间就是永久，草稿这种要长期存的就是走这条
            shuJu.put(key, new Entry(zhi, Long.MAX_VALUE));
            return;
        }
        shuJu.put(key, new Entry(zhi, System.currentTimeMillis() + ttlMiao * 1000));
    }

    public String get(String key) {
        Entry daiKan = shuJu.get(key);
        if (daiKan == null) {
            return null;
        }
        if (daiKan.guoQiLiangHao <= System.currentTimeMillis()) {
            // 读的时候顺手过期，跟清理线程双保险
            shuJu.remove(key);
            return null;
        }
        return daiKan.zhi;
    }

    public Long increment(String key, long ttlMiao) {
        // 先读旧值，没有就从 0 开始，+1 之后写回去
        String jiuZhi = get(key);
        long xinZhi = (jiuZhi == null ? 0 : Long.parseLong(jiuZhi)) + 1;
        set(key, String.valueOf(xinZhi), ttlMiao);
        return xinZhi;
    }

    public void delete(String key) {
        shuJu.remove(key);
    }

    public void deleteByPrefix(String qianZhui) {
        // keys() 在 Redis 里是 KEYS 命令，量大时阻塞。生产要换 SCAN，
        // 单机内存版数据量小，直接遍历删就行
        for (String key : shuJu.keySet()) {
            if (key.startsWith(qianZhui)) {
                shuJu.remove(key);
            }
        }
    }

    public Collection<String> keys(String qianZhui) {
        // 给 UserPermissionService.evictAll 这种批量删除用
        return shuJu.keySet().stream().filter(k -> k.startsWith(qianZhui))
                .collect(java.util.stream.Collectors.toList());
    }
}
