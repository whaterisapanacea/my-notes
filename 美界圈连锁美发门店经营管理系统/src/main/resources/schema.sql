-- 美界圈连锁美发门店经营管理系统建表脚本（SQLite 方言）
-- 程序首次启动时自动执行，重复启动不会重复建表

CREATE TABLE IF NOT EXISTS men_dian (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    men_dian_ming TEXT NOT NULL,
    di_zhi TEXT,
    dian_hua TEXT,
    dian_zhang TEXT,
    ying_ye_shi_jian TEXT,
    gong_wei_shu INTEGER NOT NULL DEFAULT 6,
    zhuang_tai TEXT NOT NULL DEFAULT '营业中',
    chuang_jian_shi_jian TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS fa_xing_shi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gong_hao TEXT NOT NULL UNIQUE,
    xing_ming TEXT NOT NULL,
    dian_hua TEXT NOT NULL UNIQUE,
    zhi_ji TEXT NOT NULL,
    shan_chang TEXT,
    men_dian_id INTEGER NOT NULL,
    ti_cheng REAL NOT NULL DEFAULT 10.00,
    ru_zhi_ri_qi TEXT,
    zhuang_tai TEXT NOT NULL DEFAULT '在职',
    bei_zhu TEXT,
    chuang_jian_shi_jian TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (men_dian_id) REFERENCES men_dian(id)
);
CREATE INDEX IF NOT EXISTS idx_fxs_men_dian ON fa_xing_shi (men_dian_id);
CREATE INDEX IF NOT EXISTS idx_fxs_zhuang_tai ON fa_xing_shi (zhuang_tai);

CREATE TABLE IF NOT EXISTS xiang_mu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    xiang_mu_bian_ma TEXT NOT NULL UNIQUE,
    xiang_mu_ming TEXT NOT NULL,
    fen_lei TEXT NOT NULL,
    biao_zhun_jia REAL NOT NULL,
    hui_yuan_jia REAL NOT NULL,
    shi_chang INTEGER NOT NULL,
    hao_cai_cheng_ben REAL NOT NULL DEFAULT 0.00,
    zhuang_tai TEXT NOT NULL DEFAULT '上架',
    shuo_ming TEXT
);
CREATE INDEX IF NOT EXISTS idx_xm_fen_lei ON xiang_mu (fen_lei);
CREATE INDEX IF NOT EXISTS idx_xm_zhuang_tai ON xiang_mu (zhuang_tai);

CREATE TABLE IF NOT EXISTS hui_yuan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ka_hao TEXT NOT NULL UNIQUE,
    xing_ming TEXT NOT NULL,
    dian_hua TEXT NOT NULL UNIQUE,
    deng_ji TEXT NOT NULL DEFAULT '普通',
    yu_e REAL NOT NULL DEFAULT 0.00,
    lei_ji_chong_zhi REAL NOT NULL DEFAULT 0.00,
    lei_ji_xiao_fei REAL NOT NULL DEFAULT 0.00,
    men_dian_id INTEGER NOT NULL,
    kai_ka_ri_qi TEXT,
    zhuang_tai TEXT NOT NULL DEFAULT '正常',
    chuang_jian_shi_jian TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (men_dian_id) REFERENCES men_dian(id)
);
CREATE INDEX IF NOT EXISTS idx_hy_men_dian ON hui_yuan (men_dian_id);
CREATE INDEX IF NOT EXISTS idx_hy_deng_ji ON hui_yuan (deng_ji);

CREATE TABLE IF NOT EXISTS yu_yue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    yu_yue_hao TEXT NOT NULL UNIQUE,
    gu_ke_xing_ming TEXT NOT NULL,
    gu_ke_dian_hua TEXT NOT NULL,
    men_dian_id INTEGER NOT NULL,
    fa_xing_shi_id INTEGER NOT NULL,
    xiang_mu_id INTEGER,
    gong_wei_hao TEXT NOT NULL,
    yu_yue_shi_jian TEXT NOT NULL,
    yu_ji_shi_chang INTEGER NOT NULL DEFAULT 60,
    zhuang_tai TEXT NOT NULL DEFAULT '待确认',
    bei_zhu TEXT,
    chuang_jian_shi_jian TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (men_dian_id) REFERENCES men_dian(id),
    FOREIGN KEY (fa_xing_shi_id) REFERENCES fa_xing_shi(id),
    FOREIGN KEY (xiang_mu_id) REFERENCES xiang_mu(id)
);
CREATE INDEX IF NOT EXISTS idx_yy_shi_jian ON yu_yue (yu_yue_shi_jian);
CREATE INDEX IF NOT EXISTS idx_yy_fxs ON yu_yue (fa_xing_shi_id);
CREATE INDEX IF NOT EXISTS idx_yy_zhuang_tai ON yu_yue (zhuang_tai);

CREATE TABLE IF NOT EXISTS gong_dan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gong_dan_hao TEXT NOT NULL UNIQUE,
    hui_yuan_id INTEGER,
    gu_ke_xing_ming TEXT,
    men_dian_id INTEGER NOT NULL,
    fa_xing_shi_id INTEGER NOT NULL,
    yuan_jia_he_ji REAL NOT NULL,
    zhe_kou REAL NOT NULL DEFAULT 1.00,
    ying_shou REAL NOT NULL,
    shi_shou REAL NOT NULL,
    zhi_fu_fang_shi TEXT NOT NULL,
    ping_fen INTEGER,
    ping_jia TEXT,
    zhuang_tai TEXT NOT NULL DEFAULT '已收款',
    bei_zhu TEXT,
    kai_dan_shi_jian TEXT NOT NULL,
    tui_dan_shi_jian TEXT,
    FOREIGN KEY (men_dian_id) REFERENCES men_dian(id),
    FOREIGN KEY (fa_xing_shi_id) REFERENCES fa_xing_shi(id),
    FOREIGN KEY (hui_yuan_id) REFERENCES hui_yuan(id)
);
CREATE INDEX IF NOT EXISTS idx_gd_shi_jian ON gong_dan (kai_dan_shi_jian);
CREATE INDEX IF NOT EXISTS idx_gd_men_dian ON gong_dan (men_dian_id);
CREATE INDEX IF NOT EXISTS idx_gd_fxs ON gong_dan (fa_xing_shi_id);
CREATE INDEX IF NOT EXISTS idx_gd_zhuang_tai ON gong_dan (zhuang_tai);
CREATE INDEX IF NOT EXISTS idx_gd_hui_yuan ON gong_dan (hui_yuan_id);

CREATE TABLE IF NOT EXISTS gong_dan_xiang_mu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gong_dan_id INTEGER NOT NULL,
    xiang_mu_id INTEGER NOT NULL,
    xiang_mu_ming TEXT NOT NULL,
    dan_jia REAL NOT NULL,
    shu_liang INTEGER NOT NULL DEFAULT 1,
    jin_e REAL NOT NULL,
    FOREIGN KEY (gong_dan_id) REFERENCES gong_dan(id),
    FOREIGN KEY (xiang_mu_id) REFERENCES xiang_mu(id)
);
CREATE INDEX IF NOT EXISTS idx_gdxm_gd ON gong_dan_xiang_mu (gong_dan_id);
CREATE INDEX IF NOT EXISTS idx_gdxm_xm ON gong_dan_xiang_mu (xiang_mu_id);

CREATE TABLE IF NOT EXISTS hao_cai (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hao_cai_bian_ma TEXT NOT NULL UNIQUE,
    ming_cheng TEXT NOT NULL,
    fen_lei TEXT NOT NULL,
    dan_wei TEXT NOT NULL DEFAULT '瓶',
    ku_cun INTEGER NOT NULL DEFAULT 0,
    an_quan_ku_cun INTEGER NOT NULL DEFAULT 0,
    jin_jia REAL NOT NULL DEFAULT 0.00,
    gong_ying_shang TEXT,
    men_dian_id INTEGER NOT NULL,
    zhuang_tai TEXT NOT NULL DEFAULT '正常',
    FOREIGN KEY (men_dian_id) REFERENCES men_dian(id)
);
CREATE INDEX IF NOT EXISTS idx_hc_men_dian ON hao_cai (men_dian_id);
CREATE INDEX IF NOT EXISTS idx_hc_fen_lei ON hao_cai (fen_lei);

CREATE TABLE IF NOT EXISTS gong_dan_hao_cai (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gong_dan_id INTEGER NOT NULL,
    hao_cai_id INTEGER NOT NULL,
    hao_cai_ming TEXT NOT NULL,
    dan_jia REAL NOT NULL,
    shu_liang INTEGER NOT NULL,
    jin_e REAL NOT NULL,
    FOREIGN KEY (gong_dan_id) REFERENCES gong_dan(id),
    FOREIGN KEY (hao_cai_id) REFERENCES hao_cai(id)
);
CREATE INDEX IF NOT EXISTS idx_gdhc_gd ON gong_dan_hao_cai (gong_dan_id);
CREATE INDEX IF NOT EXISTS idx_gdhc_hc ON gong_dan_hao_cai (hao_cai_id);

CREATE TABLE IF NOT EXISTS hao_cai_liu_shui (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hao_cai_id INTEGER NOT NULL,
    lei_xing TEXT NOT NULL,
    shu_liang INTEGER NOT NULL,
    qian_ku_cun INTEGER NOT NULL,
    hou_ku_cun INTEGER NOT NULL,
    guan_lian_gong_dan TEXT,
    cao_zuo_ren TEXT,
    chuang_jian_shi_jian TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (hao_cai_id) REFERENCES hao_cai(id)
);
CREATE INDEX IF NOT EXISTS idx_hcls_hc ON hao_cai_liu_shui (hao_cai_id);
CREATE INDEX IF NOT EXISTS idx_hcls_shi_jian ON hao_cai_liu_shui (chuang_jian_shi_jian);

CREATE TABLE IF NOT EXISTS chong_zhi_jilu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hui_yuan_id INTEGER NOT NULL,
    chong_zhi_jin_e REAL NOT NULL,
    zeng_song_jin_e REAL NOT NULL DEFAULT 0.00,
    zhi_fu_fang_shi TEXT NOT NULL,
    cao_zuo_ren TEXT,
    chuang_jian_shi_jian TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (hui_yuan_id) REFERENCES hui_yuan(id)
);
CREATE INDEX IF NOT EXISTS idx_czjl_hy ON chong_zhi_jilu (hui_yuan_id);
CREATE INDEX IF NOT EXISTS idx_czjl_shi_jian ON chong_zhi_jilu (chuang_jian_shi_jian);

CREATE TABLE IF NOT EXISTS xiao_fei_liu_shui (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hui_yuan_id INTEGER NOT NULL,
    gong_dan_hao TEXT NOT NULL,
    xiao_fei_jin_e REAL NOT NULL,
    yu_e_after REAL NOT NULL,
    chuang_jian_shi_jian TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (hui_yuan_id) REFERENCES hui_yuan(id)
);
CREATE INDEX IF NOT EXISTS idx_xfls_hy ON xiao_fei_liu_shui (hui_yuan_id);
CREATE INDEX IF NOT EXISTS idx_xfls_gd ON xiao_fei_liu_shui (gong_dan_hao);

CREATE TABLE IF NOT EXISTS xi_tong_pei_zhi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pei_zhi_jian TEXT NOT NULL UNIQUE,
    pei_zhi_ming TEXT NOT NULL,
    pei_zhi_zhi TEXT NOT NULL,
    fen_zu TEXT NOT NULL,
    shuo_ming TEXT,
    geng_xin_shi_jian TEXT DEFAULT (datetime('now','localtime'))
);
CREATE INDEX IF NOT EXISTS idx_pz_fen_zu ON xi_tong_pei_zhi (fen_zu);
