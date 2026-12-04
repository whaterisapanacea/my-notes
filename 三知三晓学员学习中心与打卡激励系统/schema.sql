-- 建表脚本，SQLite 方言，应用启动时执行
-- 学员基础数据
CREATE TABLE IF NOT EXISTS xuesheng (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ming_cheng TEXT NOT NULL,
  ban_ji TEXT DEFAULT '',
  xue_nian TEXT DEFAULT ''
);

-- 我的课程
CREATE TABLE IF NOT EXISTS kecheng (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ming_cheng TEXT NOT NULL,
  lei_xing TEXT DEFAULT '',
  ren_dao TEXT DEFAULT '',
  shi_jian TEXT DEFAULT '',
  di_fang TEXT DEFAULT '',
  zhuang_tai TEXT DEFAULT '在读'
);

-- 我的课表
CREATE TABLE IF NOT EXISTS kebiao (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ke_cheng_id INTEGER NOT NULL,
  xing_qi TEXT NOT NULL,
  jie_ci TEXT DEFAULT '',
  jiao_shi TEXT DEFAULT ''
);

-- 上课提醒
CREATE TABLE IF NOT EXISTS rangxing (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ke_cheng_id INTEGER NOT NULL,
  shi_jian TEXT NOT NULL,
  fang_shi TEXT DEFAULT '站内提醒',
  zhuang_tai TEXT DEFAULT '待提醒'
);

-- 作业任务
CREATE TABLE IF NOT EXISTS zuoye (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ke_cheng_id INTEGER NOT NULL,
  ming_cheng TEXT NOT NULL,
  bu_shu_ri_qi TEXT DEFAULT '',
  jie_zhi_ri_qi TEXT DEFAULT '',
  zhuang_tai TEXT DEFAULT '未完成'
);

-- 练习记录
CREATE TABLE IF NOT EXISTS lianxi (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ke_cheng_id INTEGER NOT NULL,
  lei_xing TEXT DEFAULT '',
  shi_chang REAL DEFAULT 0,
  de_fen REAL DEFAULT 0,
  ri_qi TEXT DEFAULT ''
);

-- 学习计划
CREATE TABLE IF NOT EXISTS jihua (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  ming_cheng TEXT NOT NULL,
  qi_shi TEXT DEFAULT '',
  zhi_jie TEXT DEFAULT '',
  miao_shu TEXT DEFAULT '',
  jin_du INTEGER DEFAULT 0,
  zhuang_tai TEXT DEFAULT '进行中'
);

-- 学习时长记录
CREATE TABLE IF NOT EXISTS shichang (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  ke_cheng_id INTEGER NOT NULL,
  shi_chang REAL DEFAULT 0,
  ri_qi TEXT DEFAULT ''
);

-- 阶段目标
CREATE TABLE IF NOT EXISTS mubiao (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  ming_cheng TEXT NOT NULL,
  jie_duan TEXT DEFAULT '',
  zhi_biao TEXT DEFAULT '',
  mu_biao_zhi REAL DEFAULT 0,
  dang_qian_zhi REAL DEFAULT 0
);

-- 每日签到
CREATE TABLE IF NOT EXISTS qiandao (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  ri_qi TEXT NOT NULL,
  lianxu_da_ka INTEGER DEFAULT 1,
  zhuang_tai TEXT DEFAULT '已签到'
);

-- 补签卡
CREATE TABLE IF NOT EXISTS buqian (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  ka_hao TEXT NOT NULL,
  shu_liang INTEGER DEFAULT 1,
  zhuang_tai TEXT DEFAULT '未使用'
);

-- 签到奖励
CREATE TABLE IF NOT EXISTS jiangli (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  lei_xing TEXT NOT NULL,
  jiang_fen INTEGER DEFAULT 0,
  fa_fang_ri_qi TEXT DEFAULT ''
);

-- 积分账户
CREATE TABLE IF NOT EXISTS jifen_account (
  xue_sheng_id INTEGER PRIMARY KEY,
  dang_qian INTEGER DEFAULT 0,
  lei_ji_huo_de INTEGER DEFAULT 0,
  lei_ji_xiao_fei INTEGER DEFAULT 0
);

-- 积分流水
CREATE TABLE IF NOT EXISTS jifen_journal (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  yi_dong INTEGER NOT NULL,
  lei_xing TEXT DEFAULT '',
  bei_zhu TEXT DEFAULT '',
  ri_qi TEXT DEFAULT ''
);

-- 成长值
CREATE TABLE IF NOT EXISTS chengzhang (
  xue_sheng_id INTEGER PRIMARY KEY,
  zhi REAL DEFAULT 0
);

-- 勋章
CREATE TABLE IF NOT EXISTS xiangzhang (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ming_cheng TEXT NOT NULL,
  tu_biao TEXT DEFAULT '',
  tiao_jian TEXT DEFAULT '',
  fa_fang_ren_shu INTEGER DEFAULT 0
);

-- 勋章获得记录
CREATE TABLE IF NOT EXISTS xiangzhang_honor (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  xiangzhang_id INTEGER NOT NULL,
  ri_qi TEXT DEFAULT ''
);

-- 商城商品
CREATE TABLE IF NOT EXISTS shangcheng (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ming_cheng TEXT NOT NULL,
  xu_yao_ji_fen INTEGER NOT NULL,
  ku_cun INTEGER DEFAULT 0,
  zhuang_tai TEXT DEFAULT '上架'
);

-- 积分兑换记录
CREATE TABLE IF NOT EXISTS duihuan (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  shang_pin_id INTEGER NOT NULL,
  xiao_hao_ji_fen INTEGER DEFAULT 0,
  shi_jian TEXT DEFAULT ''
);

-- 家长旁看
CREATE TABLE IF NOT EXISTS jiazhang (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  ming_cheng TEXT NOT NULL,
  quan_xian TEXT DEFAULT '旁看',
  sheng_xiao_ri_qi TEXT DEFAULT ''
);

-- 家长旁看留言
CREATE TABLE IF NOT EXISTS bai_fang_ping_lun (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  bai_fang_id INTEGER NOT NULL,
  nei_rong TEXT NOT NULL,
  ping_lun_ren TEXT DEFAULT '',
  ri_qi TEXT DEFAULT ''
);

-- 学习报告
CREATE TABLE IF NOT EXISTS baogao (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  zhou_qi TEXT NOT NULL,
  sheng_cheng_ri_qi TEXT DEFAULT '',
  tui_song_status TEXT DEFAULT '待推送'
);

-- 成果分享海报
CREATE TABLE IF NOT EXISTS haibao (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  ming_cheng TEXT NOT NULL,
  sheng_cheng_shi_jian TEXT DEFAULT '',
  fen_xiang_status TEXT DEFAULT '待分享'
);

-- 好友助力
CREATE TABLE IF NOT EXISTS zhuli (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  xue_sheng_id INTEGER NOT NULL,
  zhu_li_ren TEXT NOT NULL,
  zhu_li_shi_jian TEXT DEFAULT '',
  zhu_li_ji_fen INTEGER DEFAULT 0
);

-- 常用查询字段建索引
CREATE INDEX IF NOT EXISTS idx_qiandao_xs ON qiandao (xue_sheng_id, ri_qi);
CREATE INDEX IF NOT EXISTS idx_shichang_xs ON shichang (xue_sheng_id, ri_qi);
CREATE INDEX IF NOT EXISTS idx_jifen_journal ON jifen_journal (xue_sheng_id, ri_qi);
CREATE INDEX IF NOT EXISTS idx_duihuan_xs ON duihuan (xue_sheng_id);
CREATE INDEX IF NOT EXISTS idx_mubiao_xs ON mubiao (xue_sheng_id);
