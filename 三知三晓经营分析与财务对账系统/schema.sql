-- 三知三晓经营分析与财务对账系统 建表脚本
-- 主键统一 INTEGER PRIMARY KEY AUTOINCREMENT，类型用 TEXT/INTEGER/REAL

CREATE TABLE IF NOT EXISTS xiaoqu (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ming_cheng  TEXT NOT NULL,
    di_zhi      TEXT DEFAULT '',
    lian_xi_ren TEXT DEFAULT '',
    dian_hua    TEXT DEFAULT '',
    zhuang_tai TEXT DEFAULT '启用'
);

CREATE TABLE IF NOT EXISTS kecheng (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    ming_cheng      TEXT NOT NULL,
    lei_bie         TEXT DEFAULT '',
    dan_jia         REAL DEFAULT 0,
    zong_ke_shi     INTEGER DEFAULT 0,
    shi_yong_xiaoqu TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS qudao (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ming_cheng TEXT NOT NULL,
    lei_bie   TEXT DEFAULT '',
    bei_zhu   TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS dingdan (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    dingdan_hao TEXT NOT NULL UNIQUE,
    xiaoqu_id   INTEGER DEFAULT 0,
    kecheng_id  INTEGER DEFAULT 0,
    qudao_id    INTEGER DEFAULT 0,
    xueyuan     TEXT DEFAULT '',
    jin_e       REAL DEFAULT 0,
    xiaDan_shijian TEXT DEFAULT '',
    zhuang_tai TEXT DEFAULT '已支付'
);

CREATE TABLE IF NOT EXISTS zhifu_liushui (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    liushui_hao   TEXT NOT NULL UNIQUE,
    dingdan_id    INTEGER DEFAULT 0,
    zhifu_fangshi TEXT DEFAULT '',
    jin_e         REAL DEFAULT 0,
    zhifu_shijian TEXT DEFAULT '',
    zhuang_tai    TEXT DEFAULT '成功'
);

-- 经营看板数据：zhi_biao_lei_xing 区分营收/课消/到访/转化/续费/退费
CREATE TABLE IF NOT EXISTS kanban_data (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    zhou_qi         TEXT NOT NULL,
    xiaoqu_id       INTEGER DEFAULT 0,
    kecheng_id      INTEGER DEFAULT 0,
    qudao_id        INTEGER DEFAULT 0,
    dingdan_id      INTEGER DEFAULT 0,
    zhi_biao_lei_xing TEXT NOT NULL,
    zhi_zhi         REAL DEFAULT 0,
    shu_liang       INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS duizhang (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    duizhang_hao    TEXT NOT NULL UNIQUE,
    xiaoqu_id       INTEGER DEFAULT 0,
    duizhang_ri_qi  TEXT NOT NULL,
    zhuang_tai      TEXT DEFAULT '待处理',
    chang_kuan_hui_jia REAL DEFAULT 0,
    duan_kuan_hui_jia  REAL DEFAULT 0,
    lou_dan_shu     INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS chang_duan_kuan (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    duizhang_id  INTEGER DEFAULT 0,
    lei_xing     TEXT DEFAULT '',
    jin_e        REAL DEFAULT 0,
    dingdan_id   INTEGER DEFAULT 0,
    shuo_ming    TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS lou_dan (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    duizhang_id  INTEGER DEFAULT 0,
    dingdan_id   INTEGER DEFAULT 0,
    jin_e        REAL DEFAULT 0,
    shuo_ming    TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS cha_e (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    cha_e_hao   TEXT NOT NULL UNIQUE,
    dingdan_id  INTEGER DEFAULT 0,
    shi_shou    REAL DEFAULT 0,
    ke_xiao     REAL DEFAULT 0,
    cha_e       REAL DEFAULT 0,
    he_xiao_ri_qi TEXT DEFAULT '',
    zhuang_tai  TEXT DEFAULT '待核对'
);

CREATE TABLE IF NOT EXISTS tuifei_shenqing (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    shen_qing_hao    TEXT NOT NULL UNIQUE,
    dingdan_id       INTEGER DEFAULT 0,
    xueyuan          TEXT DEFAULT '',
    xiaoqu_id        INTEGER DEFAULT 0,
    tui_fei_jin_e    REAL DEFAULT 0,
    yu_yin           TEXT DEFAULT '',
    shen_qing_ren    TEXT DEFAULT '',
    shen_qing_shijian TEXT DEFAULT '',
    zhuang_tai       TEXT DEFAULT '待审批'
);

CREATE TABLE IF NOT EXISTS tuifei_shenpi (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    shen_qing_id  INTEGER DEFAULT 0,
    shen_pi_ren   TEXT DEFAULT '',
    shen_pi_jie_guo TEXT DEFAULT '',
    yi_jian       TEXT DEFAULT '',
    shen_pi_shijian TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS tuifei_jindu (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    shen_qing_id  INTEGER DEFAULT 0,
    jie_dian      TEXT DEFAULT '',
    jie_dian_shijian TEXT DEFAULT '',
    zhuang_tai    TEXT DEFAULT '进行中'
);

CREATE TABLE IF NOT EXISTS fapiao (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    fapiao_hao    TEXT NOT NULL UNIQUE,
    dingdan_id    INTEGER DEFAULT 0,
    kai_piao_jin_e REAL DEFAULT 0,
    shui_lv       REAL DEFAULT 0,
    shui_e        REAL DEFAULT 0,
    kai_piao_shijian TEXT DEFAULT '',
    zhuang_tai    TEXT DEFAULT '未开票'
);

CREATE TABLE IF NOT EXISTS shuiwu (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    shui_zhong     TEXT NOT NULL,
    shui_lv        REAL DEFAULT 0,
    shi_yong_fan_wei TEXT DEFAULT '',
    sheng_xiao_ri_qi TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS baobiao_daochu (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    baobiao_lei_xing TEXT NOT NULL,
    dao_chu_shijian TEXT DEFAULT '',
    shui_jian_fan_wei TEXT DEFAULT '',
    xiaoqu_id     INTEGER DEFAULT 0,
    wen_jian_ming TEXT DEFAULT '',
    zhuang_tai    TEXT DEFAULT '已导出'
);

CREATE TABLE IF NOT EXISTS yujing (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    yujing_hao    TEXT NOT NULL UNIQUE,
    zhi_biao      TEXT DEFAULT '',
    yujing_deng_ji TEXT DEFAULT '',
    shi_ji_zhi    REAL DEFAULT 0,
    yu_zhi        REAL DEFAULT 0,
    fa_xian_shijian TEXT DEFAULT '',
    zhuang_tai    TEXT DEFAULT '未处理'
);

CREATE TABLE IF NOT EXISTS ribao (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ribao_ri_qi   TEXT NOT NULL,
    xiaoqu_id     INTEGER DEFAULT 0,
    ying_shou     REAL DEFAULT 0,
    ke_xiao       REAL DEFAULT 0,
    yu_jing_shu   INTEGER DEFAULT 0,
    tui_song_shijian TEXT DEFAULT '',
    zhuang_tai    TEXT DEFAULT '已推送'
);

CREATE TABLE IF NOT EXISTS tui_song_peizhi (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    tui_song_shijian TEXT NOT NULL,
    jie_shou_ren  TEXT DEFAULT '',
    qiyong        INTEGER DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_dingdan_xiaoqu ON dingdan (xiaoqu_id);
CREATE INDEX IF NOT EXISTS idx_dingdan_kecheng ON dingdan (kecheng_id);
CREATE INDEX IF NOT EXISTS idx_zhifu_dingdan ON zhifu_liushui (dingdan_id);
CREATE INDEX IF NOT EXISTS idx_kanban_lei_xing ON kanban_data (zhi_biao_lei_xing);
CREATE INDEX IF NOT EXISTS idx_kanban_zhouqi ON kanban_data (zhou_qi);
CREATE INDEX IF NOT EXISTS idx_duizhang_riqi ON duizhang (duizhang_ri_qi);
CREATE INDEX IF NOT EXISTS idx_yujing_shijian ON yujing (fa_xian_shijian);
CREATE INDEX IF NOT EXISTS idx_ribao_riqi ON ribao (ribao_ri_qi);
