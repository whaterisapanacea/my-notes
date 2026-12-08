-- 并蒂数字化婚恋活动智能调度管理系统 建表脚本
-- 主键统一 INTEGER PRIMARY KEY AUTOINCREMENT，时间存 TEXT（yyyy-MM-dd HH:mm:ss）

CREATE TABLE IF NOT EXISTS denglu_yong_hu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    mi_ma TEXT NOT NULL,
    xing_ming TEXT NOT NULL,
    chuang_jian_shijian TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS denglu_session (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token TEXT NOT NULL UNIQUE,
    yong_hu_id INTEGER NOT NULL,
    chuang_jian_shijian TEXT NOT NULL,
    shi_xiao INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS zhuan_chang (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ming_cheng TEXT NOT NULL,
    zhu_ti TEXT NOT NULL,
    bao_ming_jiezhi_shijian TEXT NOT NULL,
    huo_dong_kaishi_shijian TEXT NOT NULL,
    ren_shang_xian_e INTEGER NOT NULL,
    jian_jie TEXT NOT NULL DEFAULT '',
    zhuang_tai TEXT NOT NULL DEFAULT 'weikaishi',
    chuang_jian_shijian TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS huo_dong (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ming_cheng TEXT NOT NULL,
    lei_xing TEXT NOT NULL,
    di_zhi TEXT NOT NULL,
    kaishi_shijian TEXT NOT NULL,
    jieshu_shijian TEXT NOT NULL,
    ren_shang_xian_e INTEGER NOT NULL,
    fei_yong REAL NOT NULL DEFAULT 0,
    shuo_ming TEXT NOT NULL DEFAULT '',
    zhuang_tai TEXT NOT NULL DEFAULT 'daishenqing',
    chuang_jian_shijian TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bao_ming (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    xing_ming TEXT NOT NULL,
    xing_bie TEXT NOT NULL,
    nian_ling INTEGER NOT NULL,
    dian_hua TEXT NOT NULL,
    zhi_ye TEXT NOT NULL DEFAULT '',
    cheng_shi TEXT NOT NULL DEFAULT '',
    yao_qiu TEXT NOT NULL DEFAULT '',
    zhuan_chao_id INTEGER,
    huo_dong_id INTEGER,
    pai_qi_id INTEGER,
    bao_ming_shijian TEXT NOT NULL,
    shen_he TEXT NOT NULL DEFAULT 'daishenhe',
    fen_zu_id INTEGER,
    chuang_jian_shijian TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fen_zu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ming_cheng TEXT NOT NULL,
    shu_ying_id INTEGER NOT NULL,
    shu_ying_lei_xing TEXT NOT NULL,
    lei_xing TEXT NOT NULL,
    zu_zhang TEXT NOT NULL DEFAULT '',
    rong_e INTEGER NOT NULL DEFAULT 0,
    chuang_jian_shijian TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pai_qi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    huo_dong_id INTEGER NOT NULL,
    zhu_ti TEXT NOT NULL,
    kaishi_shijian TEXT NOT NULL,
    jieshu_shijian TEXT NOT NULL,
    lei_xing TEXT NOT NULL,
    chang_di TEXT NOT NULL,
    zhu_ren TEXT NOT NULL DEFAULT '',
    rong_e INTEGER NOT NULL,
    zhuang_tai TEXT NOT NULL DEFAULT 'paipanZhong',
    chuang_jian_shijian TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS qian_dao (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bao_ming_id INTEGER NOT NULL,
    ming_zi TEXT NOT NULL,
    huo_dong_id INTEGER,
    zhuan_chao_id INTEGER,
    pai_qi_id INTEGER,
    qian_dao_shijian TEXT NOT NULL,
    fang_shi TEXT NOT NULL DEFAULT 'shou_dong',
    zhuang_tai TEXT NOT NULL DEFAULT 'yi_qiandao',
    bian_hao TEXT NOT NULL,
    chuang_jian_shijian TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_bao_ming_dian_hua ON bao_ming (dian_hua);
CREATE INDEX IF NOT EXISTS idx_bao_ming_zhuan_chao ON bao_ming (zhuan_chao_id);
CREATE INDEX IF NOT EXISTS idx_bao_ming_huo_dong ON bao_ming (huo_dong_id);
CREATE INDEX IF NOT EXISTS idx_bao_ming_shen_he ON bao_ming (shen_he);
CREATE INDEX IF NOT EXISTS idx_qian_dao_bao_ming ON qian_dao (bao_ming_id);
CREATE INDEX IF NOT EXISTS idx_pai_qi_huo_dong ON pai_qi (huo_dong_id);
CREATE INDEX IF NOT EXISTS idx_fen_zu_shu_ying ON fen_zu (shu_ying_id);
CREATE INDEX IF NOT EXISTS idx_zhuan_chang_zhuang_tai ON zhuan_chang (zhuang_tai);
CREATE INDEX IF NOT EXISTS idx_huo_dong_zhuang_tai ON huo_dong (zhuang_tai);
