-- 入驻单位数智审核服务系统建表脚本，SQLite 方言
-- 主键统一 INTEGER PRIMARY KEY AUTOINCREMENT，建表全部 IF NOT EXISTS，可重复执行

CREATE TABLE IF NOT EXISTS sys_user (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    account     TEXT NOT NULL UNIQUE,
    miMa        TEXT NOT NULL,
    miMaSalt    TEXT NOT NULL,
    xingMing    TEXT NOT NULL,
    jiaoSe      TEXT NOT NULL,
    zhuangTai   INTEGER NOT NULL DEFAULT 1,
    chuangJianShiJian TEXT NOT NULL,
    lastLoginTime TEXT,
    loginFailCount INTEGER NOT NULL DEFAULT 0,
    loginLockedUntil REAL
);

CREATE TABLE IF NOT EXISTS sys_session (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    token       TEXT NOT NULL UNIQUE,
    yongHuId    INTEGER NOT NULL,
    chuangJianShiJian TEXT NOT NULL,
    guoQiShiJian TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dengji_dan (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    danHao          TEXT NOT NULL UNIQUE,
    danWeiMingCheng TEXT NOT NULL,
    tongYiSheHuiXinYongDaiMa TEXT NOT NULL,
    zhuTiLeiXing    TEXT NOT NULL,
    hangYe          TEXT NOT NULL,
    guiShuDi        TEXT NOT NULL,
    lianXiRen       TEXT NOT NULL,
    lianXiDianHua   TEXT NOT NULL,
    youXiang        TEXT,
    danWeiJieShao   TEXT,
    zhuangTai       TEXT NOT NULL,
    tianBaoZhuangTai TEXT NOT NULL DEFAULT 'weiTianBao',
    tiJiaoRen       TEXT NOT NULL,
    tiJiaoShiJian   TEXT NOT NULL,
    shenHeJieDuan   INTEGER NOT NULL DEFAULT 1,
    guiDangShiJian  TEXT
);

CREATE INDEX IF NOT EXISTS idx_dengji_daima ON dengji_dan (tongYiSheHuiXinYongDaiMa);
CREATE INDEX IF NOT EXISTS idx_dengji_mingcheng ON dengji_dan (danWeiMingCheng);
CREATE INDEX IF NOT EXISTS idx_dengji_zhuangTai ON dengji_dan (zhuangTai);

CREATE TABLE IF NOT EXISTS dengji_ziLiao (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    dengjiId    INTEGER NOT NULL,
    qiYeZiLiao  TEXT,
    jiGouZiLiao TEXT,
    tianBaoShiJian TEXT NOT NULL,
    UNIQUE (dengjiId)
);

CREATE TABLE IF NOT EXISTS dengji_wenJian (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    dengjiId    INTEGER NOT NULL,
    wenJianMingCheng TEXT NOT NULL,
    wenJianLeiXing TEXT NOT NULL,
    wenJianXing  TEXT NOT NULL,
    wenJianDao   TEXT NOT NULL,
    daoRuShiJian TEXT NOT NULL,
    shangChuanRen TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_wenjian_dengji ON dengji_wenJian (dengjiId);

CREATE TABLE IF NOT EXISTS shenHe_liuCheng (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    xuHao       INTEGER NOT NULL UNIQUE,
    huanJieMingCheng TEXT NOT NULL,
    shenHeRenId INTEGER,
    beiZhu      TEXT
);

CREATE TABLE IF NOT EXISTS shenHe_jieDuan (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    dengjiId    INTEGER NOT NULL,
    huanJieXuHao INTEGER NOT NULL,
    huanJieMingCheng TEXT NOT NULL,
    shenHeRen   TEXT,
    shenHeRenId INTEGER,
    shenHeYiJian TEXT NOT NULL,
    jieGuo      TEXT NOT NULL,
    boHuiYuanYin TEXT,
    shenHeShiJian TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_jieduan_dengji ON shenHe_jieDuan (dengjiId);

CREATE TABLE IF NOT EXISTS dangAn (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    dangAnBianHao   TEXT NOT NULL UNIQUE,
    danWeiMingCheng TEXT NOT NULL,
    tongYiSheHuiXinYongDaiMa TEXT NOT NULL,
    zhuTiLeiXing    TEXT NOT NULL,
    hangYe          TEXT NOT NULL,
    guiShuDi        TEXT NOT NULL,
    lianXiRen       TEXT NOT NULL,
    lianXiDianHua   TEXT NOT NULL,
    youXiang        TEXT,
    danWeiJieShao   TEXT,
    zhuangTai       TEXT NOT NULL,
    guiDangShiJian  TEXT NOT NULL,
    guanLianDengJiId INTEGER
);

CREATE INDEX IF NOT EXISTS idx_dangan_daima ON dangAn (tongYiSheHuiXinYongDaiMa);

CREATE TABLE IF NOT EXISTS bianGeng (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    bianGengBianHao TEXT NOT NULL UNIQUE,
    dangAnId        INTEGER NOT NULL,
    danWeiMingCheng TEXT NOT NULL,
    bianGengZiDuan  TEXT NOT NULL,
    jiuZhi          TEXT NOT NULL,
    xinZhi          TEXT NOT NULL,
    bianGengYuanYin TEXT NOT NULL,
    zhuangTai       TEXT NOT NULL,
    tiJiaoRen       TEXT NOT NULL,
    tiJiaoShiJian   TEXT NOT NULL,
    shenHeRen       TEXT,
    shenHeShiJian   TEXT
);

CREATE INDEX IF NOT EXISTS idx_bianged_dangan ON bianGeng (dangAnId);

CREATE TABLE IF NOT EXISTS dengji_bianGeng_riZhi (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    dengjiId    INTEGER NOT NULL,
    ziDuan      TEXT NOT NULL,
    jiuZhi      TEXT NOT NULL,
    xinZhi      TEXT NOT NULL,
    bianGengRen TEXT NOT NULL,
    bianGengShiJian TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_dengjibg_dengji ON dengji_bianGeng_riZhi (dengjiId);

CREATE TABLE IF NOT EXISTS caiLiao_qingDan (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    zhuTiLeiXing TEXT NOT NULL,
    leiXing     TEXT NOT NULL,
    leiXingMingCheng TEXT NOT NULL,
    biXiao      INTEGER NOT NULL DEFAULT 0,
    beiZhu      TEXT,
    UNIQUE (zhuTiLeiXing, leiXing)
);

CREATE INDEX IF NOT EXISTS idx_cailiao_leixing ON caiLiao_qingDan (zhuTiLeiXing, leiXing);

CREATE TABLE IF NOT EXISTS caoZuo_riZhi (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    caoZuoLeiXing TEXT NOT NULL,
    caoZuoRen   TEXT NOT NULL,
    caoZuoRenId INTEGER,
    guanLianBianHao TEXT,
    neiRong     TEXT NOT NULL,
    caoZuoShiJian TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_rizhi_leixing ON caoZuo_riZhi (caoZuoLeiXing);
CREATE INDEX IF NOT EXISTS idx_rizhi_shijian ON caoZuo_riZhi (caoZuoShiJian);

CREATE TABLE IF NOT EXISTS ziDian_hangYe (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    hangYeMingCheng TEXT NOT NULL UNIQUE,
    xuHao       INTEGER NOT NULL,
    beiZhu      TEXT
);

CREATE TABLE IF NOT EXISTS ziDian_diFang (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    diFangMingCheng TEXT NOT NULL UNIQUE,
    shengFen     TEXT NOT NULL,
    shiXian      TEXT NOT NULL,
    xuHao        INTEGER NOT NULL,
    beiZhu       TEXT
);
