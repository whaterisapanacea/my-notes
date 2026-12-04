-- 初始演示数据，INSERT OR IGNORE 避免重启重复插入

INSERT OR IGNORE INTO xuesheng (id, ming_cheng, ban_ji, xue_nian) VALUES
  (1, '李知行', '启蒙一班', '2026级'),
  (2, '王晓晓', '启蒙一班', '2026级'),
  (3, '张子轩', '启蒙二班', '2026级'),
  (4, '刘思远', '启蒙二班', '2026级'),
  (5, '陈雨桐', '启蒙一班', '2026级');

INSERT OR IGNORE INTO kecheng (id, ming_cheng, lei_xing, ren_dao, shi_jian, di_fang, zhuang_tai) VALUES
  (1, '趣味识字', '语言', '王老师', '周一 16:00-17:30', '一楼教室A', '在读'),
  (2, '数感启蒙', '数学', '李老师', '周三 16:00-17:30', '一楼教室B', '在读'),
  (3, '英语磨耳朵', '英语', 'Amy老师', '周五 16:00-17:30', '二楼绘本角', '在读');

INSERT OR IGNORE INTO kebiao (id, ke_cheng_id, xing_qi, jie_ci, jiao_shi) VALUES
  (1, 1, '周一', '第3-4节', '一楼教室A'),
  (2, 2, '周三', '第3-4节', '一楼教室B'),
  (3, 3, '周五', '第3-4节', '二楼绘本角');

INSERT OR IGNORE INTO rangxing (id, ke_cheng_id, shi_jian, fang_shi, zhuang_tai) VALUES
  (1, 1, '周一 15:40', '站内提醒', '待提醒'),
  (2, 2, '周三 15:40', '站内提醒', '待提醒'),
  (3, 3, '周五 15:40', '站内提醒', '待提醒');

INSERT OR IGNORE INTO zuoye (id, ke_cheng_id, ming_cheng, bu_shu_ri_qi, jie_zhi_ri_qi, zhuang_tai) VALUES
  (1, 1, '识字卡片认读20张', '2026-11-20', '2026-11-27', '未完成'),
  (2, 2, '数感小游戏第5关', '2026-11-21', '2026-11-28', '已完成');

INSERT OR IGNORE INTO lianxi (id, ke_cheng_id, lei_xing, shi_chang, de_fen, ri_qi) VALUES
  (1, 1, '认读练习', 30, 92, '2026-11-20'),
  (2, 2, '口算练习', 25, 88, '2026-11-21');

INSERT OR IGNORE INTO jihua (id, xue_sheng_id, ming_cheng, qi_shi, zhi_jie, miao_shu, jin_du, zhuang_tai) VALUES
  (1, 1, '每日识字打卡', '2026-11-01', '2026-12-31', '每天认读10张识字卡', 45, '进行中'),
  (2, 2, '数学思维周计划', '2026-11-18', '2026-11-24', '完成数感小游戏第5-7关', 60, '进行中');

INSERT OR IGNORE INTO shichang (id, xue_sheng_id, ke_cheng_id, shi_chang, ri_qi) VALUES
  (1, 1, 1, 90, '2026-11-20'),
  (2, 1, 2, 60, '2026-11-21'),
  (3, 2, 1, 75, '2026-11-20');

INSERT OR IGNORE INTO mubiao (id, xue_sheng_id, ming_cheng, jie_duan, zhi_biao, mu_biao_zhi, dang_qian_zhi) VALUES
  (1, 1, '识字量小目标', '11月', '识字卡片认读数', 100, 78),
  (2, 1, '阅读时长目标', '11月', '累计阅读分钟数', 600, 430);

INSERT OR IGNORE INTO jifen_account (xue_sheng_id, dang_qian, lei_ji_huo_de, lei_ji_xiao_fei) VALUES
  (1, 260, 260, 0),
  (2, 180, 180, 0),
  (3, 95, 95, 0),
  (4, 40, 40, 0),
  (5, 10, 10, 0);

INSERT OR IGNORE INTO chengzhang (xue_sheng_id, zhi) VALUES
  (1, 260), (2, 180), (3, 95), (4, 40), (5, 10);

INSERT OR IGNORE INTO xiangzhang (id, ming_cheng, tu_biao, tiao_jian, fa_fang_ren_shu) VALUES
  (1, '坚持之星', 'star', '连续打卡满7天', 0),
  (2, '学习小达人', 'medal', '累计学习满30小时', 0),
  (3, '积分小富翁', 'coin', '积分账户满500', 0),
  (4, '互助小天使', 'heart', '好友助力满3次', 0);

INSERT OR IGNORE INTO shangcheng (id, ming_cheng, xu_yao_ji_fen, ku_cun, zhuang_tai) VALUES
  (1, '卡通文具盒', 100, 20, '上架'),
  (2, '绘本借阅券', 200, 15, '上架'),
  (3, '课程体验券', 300, 8, '上架'),
  (4, '学习大礼包', 500, 5, '上架'),
  (5, '定制书包挂件', 150, 30, '下架');
