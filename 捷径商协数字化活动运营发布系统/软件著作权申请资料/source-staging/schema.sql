CREATE TABLE IF NOT EXISTS sys_user (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  ming_cheng TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT '普通会员',
  zhuang_tai INTEGER NOT NULL DEFAULT 1,
  last_login TEXT,
  create_time TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fenlei (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ming_cheng TEXT NOT NULL UNIQUE,
  pai_xu INTEGER NOT NULL DEFAULT 0,
  qiyong INTEGER NOT NULL DEFAULT 1,
  create_time TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS huodong (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ming_cheng TEXT NOT NULL,
  fenlei_id INTEGER,
  kaishi_shijian TEXT NOT NULL,
  jieshu_shijian TEXT NOT NULL,
  di_zhi TEXT NOT NULL,
  jianjie TEXT,
  bao_ming_shang_xian INTEGER NOT NULL DEFAULT 100,
  moban_id INTEGER,
  zhuang_tai TEXT NOT NULL DEFAULT '草稿',
  publish_time TEXT,
  create_time TEXT NOT NULL,
  FOREIGN KEY (fenlei_id) REFERENCES fenlei(id)
);

CREATE INDEX IF NOT EXISTS idx_huodong_status ON huodong(zhuang_tai);
CREATE INDEX IF NOT EXISTS idx_huodong_time ON huodong(kaishi_shijian);
CREATE INDEX IF NOT EXISTS idx_huodong_fenlei ON huodong(fenlei_id);

CREATE TABLE IF NOT EXISTS moban (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ming_cheng TEXT NOT NULL,
  shi_yong_fan_wei TEXT NOT NULL DEFAULT '全部活动',
  gai_lue TEXT,
  update_time TEXT NOT NULL,
  create_time TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS moban_field (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  moban_id INTEGER NOT NULL,
  zi_ding_yi_ming_cheng TEXT NOT NULL,
  lei_xing TEXT NOT NULL,
  bi_xu INTEGER NOT NULL DEFAULT 0,
  xu_hao INTEGER NOT NULL DEFAULT 0,
  dan_xuan TEXT,
  xuan_xiang TEXT,
  FOREIGN KEY (moban_id) REFERENCES moban(id)
);

CREATE INDEX IF NOT EXISTS idx_moban_field ON moban_field(moban_id);

CREATE TABLE IF NOT EXISTS baoming (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  huodong_id INTEGER NOT NULL,
  xing_ming TEXT NOT NULL,
  dan_wei TEXT NOT NULL,
  shou_ji_phone TEXT NOT NULL,
  you_xiang TEXT,
  zhuang_tai TEXT NOT NULL DEFAULT '待审核',
  shen_he_yi_jian TEXT,
  shen_he_ren TEXT,
  shen_he_shijian TEXT,
  ti_jiao_shijian TEXT NOT NULL,
  zi_ding_yi TEXT,
  FOREIGN KEY (huodong_id) REFERENCES huodong(id)
);

CREATE INDEX IF NOT EXISTS idx_baoming_huodong ON baoming(huodong_id);
CREATE INDEX IF NOT EXISTS idx_baoming_status ON baoming(zhuang_tai);

CREATE TABLE IF NOT EXISTS canhui (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  huodong_id INTEGER NOT NULL,
  baoming_id INTEGER,
  xing_ming TEXT NOT NULL,
  dan_wei TEXT NOT NULL,
  shou_ji_phone TEXT NOT NULL,
  qian_dao_zhuang_tai TEXT NOT NULL DEFAULT '未签到',
  qian_dao_shijian TEXT,
  he_xiao_ren TEXT,
  void_time TEXT,
  create_time TEXT NOT NULL,
  FOREIGN KEY (huodong_id) REFERENCES huodong(id)
);

CREATE INDEX IF NOT EXISTS idx_canhui_huodong ON canhui(huodong_id);

CREATE TABLE IF NOT EXISTS fujian (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  huodong_id INTEGER NOT NULL,
  wen_jian_ming TEXT NOT NULL,
  lei_xing TEXT NOT NULL,
  da_xiao INTEGER NOT NULL DEFAULT 0,
  shang_chuan_ren TEXT,
  upload_time TEXT NOT NULL,
  FOREIGN KEY (huodong_id) REFERENCES huodong(id)
);

CREATE INDEX IF NOT EXISTS idx_fujian_huodong ON fujian(huodong_id);

CREATE TABLE IF NOT EXISTS tongzhi (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  biao_ti TEXT NOT NULL,
  nei_rong TEXT NOT NULL,
  tui_song_lei_xing TEXT NOT NULL,
  tui_song_huo_dong_id INTEGER,
  tui_song_shijian TEXT NOT NULL,
  zhuang_tai TEXT NOT NULL DEFAULT '已推送',
  fa_tiao_ren TEXT,
  create_time TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_tongzhi_huodong ON tongzhi(tui_song_huo_dong_id);

CREATE TABLE IF NOT EXISTS sys_session (
  token TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL,
  create_time TEXT NOT NULL,
  FOREIGN KEY (user_id) REFERENCES sys_user(id)
);
