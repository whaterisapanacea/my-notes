-- 初始数据：管理员账号 + 演示数据，重启不会重复插入

INSERT OR IGNORE INTO denglu_yong_hu (username, mi_ma, xing_ming, chuang_jian_shijian)
VALUES ('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9',
        '平台管理员', '2026-01-02 09:00:00');

INSERT OR IGNORE INTO zhuan_chang
    (ming_cheng, zhu_ti, bao_ming_jiezhi_shijian, huo_dong_kaishi_shijian,
     ren_shang_xian_e, jian_jie, zhuang_tai, chuang_jian_shijian)
VALUES
    ('周末云端茶话专场', '线上视频茶话，30 分钟内快速破冰', '2026-12-10 22:00:00',
     '2026-12-12 19:30:00', 40, '本专场面向 25-35 岁单身青年，通过视频分组聊天完成初步匹配。',
     'baoming', '2026-12-01 10:00:00'),
    ('程序员专场', '代码之外也有诗和远方', '2026-12-15 22:00:00',
     '2026-12-18 20:00:00', 30, '为同行程序员准备的专场，先聊技术再聊生活。',
     'weikaishi', '2026-12-01 10:30:00'),
    ('年末感恩专场', '把感谢说给对的人听', '2026-12-20 22:00:00',
     '2026-12-25 19:00:00', 50, '年末最后一场专场，报名从速。',
     'weikaishi', '2026-12-02 09:00:00');

INSERT OR IGNORE INTO huo_dong
    (ming_cheng, lei_xing, di_zhi, kaishi_shijian, jieshu_shijian,
     ren_shang_xian_e, fei_yong, shuo_ming, zhuang_tai, chuang_jian_shijian)
VALUES
    ('城西公园徒步局', 'huwai tuozhan', '滨河公园南门', '2026-12-14 09:00:00',
     '2026-12-14 12:00:00', 24, 0, '轻松徒步，边走边聊，结束后统一聚餐。',
     'baoming', '2026-12-01 11:00:00'),
    ('桌游之夜', 'zhuoyou ju', '慢递咖啡馆二楼', '2026-12-16 19:00:00',
     '2026-12-16 21:30:00', 16, 68, '狼人杀与阿瓦隆，新手也能玩。',
     'baoming', '2026-12-01 11:30:00'),
    ('读书会：亲密关系', 'dushuhui', '梧桐书店活动区', '2026-12-20 14:00:00',
     '2026-12-20 17:00:00', 20, 38, '共读《亲密关系》，谈爱与被爱。',
     'daishenqing', '2026-12-02 10:00:00'),
    ('观影会：爱在黎明破晓前', 'guanyinghui', '橙天嘉禾影城 6 号厅', '2026-12-21 13:30:00',
     '2026-12-21 16:30:00', 30, 45, '看完电影聊电影。',
     'daishenqing', '2026-12-02 10:30:00');

INSERT OR IGNORE INTO fen_zu
    (ming_cheng, shu_ying_id, shu_ying_lei_xing, lei_xing, zu_zhang,
     rong_e, chuang_jian_shijian)
VALUES
    ('25-30 岁女生组', 1, 'zhuanChang', 'an_nian_dao', '林小雨', 20, '2026-12-01 10:05:00'),
    ('25-30 岁男生组', 1, 'zhuanChang', 'an_nian_dao', '陈立', 20, '2026-12-01 10:06:00'),
    ('兴趣组：户外', 2, 'huoDong', 'an_xing_qu', '王大川', 12, '2026-12-01 11:05:00'),
    ('兴趣组：桌游', 3, 'huoDong', 'an_xing_qu', '赵敏', 8, '2026-12-01 11:06:00');

INSERT OR IGNORE INTO pai_qi
    (huo_dong_id, zhu_ti, kaishi_shijian, jieshu_shijian, lei_xing, chang_di,
     zhu_ren, rong_e, zhuang_tai, chuang_jian_shijian)
VALUES
    (2, '徒步破冰分组', '2026-12-14 09:10:00', '2026-12-14 10:00:00',
     'chu_shi_jian_mian', '滨河公园南门草坪', '王大川', 24, 'paipanWancheng', '2026-12-01 11:10:00'),
    (2, '自由徒步聊天', '2026-12-14 10:10:00', '2026-12-14 12:00:00',
     'zi_you_jiao_liu', '环河步道', '王大川', 24, 'paipanWancheng', '2026-12-01 11:11:00'),
    (3, '阿瓦隆教学局', '2026-12-16 19:05:00', '2026-12-16 19:45:00',
     'cha_hua_hu_dong', '慢递咖啡馆二楼', '赵敏', 16, 'paipanWancheng', '2026-12-01 11:12:00'),
    (3, '正式对局', '2026-12-16 19:50:00', '2026-12-16 21:30:00',
     'zi_you_jiao_liu', '慢递咖啡馆二楼', '赵敏', 16, 'paipanWancheng', '2026-12-01 11:13:00');

INSERT OR IGNORE INTO bao_ming
    (xing_ming, xing_bie, nian_ling, dian_hua, zhi_ye, cheng_shi, yao_qiu,
     zhuan_chao_id, huo_dong_id, pai_qi_id, bao_ming_shijian, shen_he, fen_zu_id,
     chuang_jian_shijian)
VALUES
    ('林小雨', 'nv', 27, '13800001001', '平面设计', '杭州', '希望对方有责任心，情绪稳定',
     1, NULL, NULL, '2026-12-02 14:20:00', 'tongguo', 1, '2026-12-02 14:20:00'),
    ('陈立', 'nan', 29, '13800001002', '后端工程师', '杭州', '随和一点，喜欢做饭',
     1, NULL, NULL, '2026-12-02 14:25:00', 'tongguo', 2, '2026-12-02 14:25:00'),
    ('周倩', 'nv', 26, '13800001003', '小学老师', '杭州', '三观正，能聊得来',
     1, NULL, NULL, '2026-12-03 09:10:00', 'tongguo', 1, '2026-12-03 09:10:00'),
    ('吴昊', 'nan', 31, '13800001004', '产品经理', '上海', '女生优先，165 以上',
     1, NULL, NULL, '2026-12-03 09:15:00', 'daishenhe', NULL, '2026-12-03 09:15:00'),
    ('郑爽', 'nan', 28, '13800001005', 'UI 设计师', '杭州', '性格开朗，爱运动',
     NULL, 2, 1, '2026-12-03 10:00:00', 'tongguo', 3, '2026-12-03 10:00:00'),
    ('冯雪', 'nv', 24, '13800001006', '护士', '杭州', '希望对方稳定上进',
     NULL, 2, 1, '2026-12-03 10:05:00', 'tongguo', 3, '2026-12-03 10:05:00'),
    ('孙浩', 'nan', 33, '13800001007', '销售主管', '宁波', '真诚，有房无贷款压力',
     NULL, 3, NULL, '2026-12-04 16:00:00', 'daishenhe', NULL, '2026-12-04 16:00:00'),
    ('许静', 'nv', 30, '13800001008', '编辑', '杭州', '聊得来最重要',
     NULL, 4, NULL, '2026-12-04 16:30:00', 'tongguo', NULL, '2026-12-04 16:30:00');

INSERT OR IGNORE INTO qian_dao
    (bao_ming_id, ming_zi, huo_dong_id, zhuan_chao_id, pai_qi_id, qian_dao_shijian,
     fang_shi, zhuang_tai, bian_hao, chuang_jian_shijian)
VALUES
    (5, '郑爽', 2, NULL, 1, '2026-12-14 09:05:00', 'saoma', 'yi_qiandao', 'QD20261214001', '2026-12-14 09:05:00'),
    (6, '冯雪', 2, NULL, 1, '2026-12-14 09:06:00', 'saoma', 'yi_qiandao', 'QD20261214002', '2026-12-14 09:06:00'),
    (8, '许静', 4, NULL, NULL, '2026-12-21 13:20:00', 'shou_dong', 'yi_qiandao', 'QD20261221001', '2026-12-21 13:20:00');
