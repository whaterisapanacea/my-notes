INSERT OR IGNORE INTO men_dian
(id, men_dian_ming, di_zhi, dian_hua, dian_zhang, ying_ye_shi_jian, gong_wei_shu, zhuang_tai)
VALUES
(1, '美界圈中山路旗舰店', '厦门市思明区中山路168号', '0592-2688001', '陈美华', '09:00-21:30', 8, '营业中'),
(2, '美界圈湖里万达店', '厦门市湖里区仙岳路4666号万达广场3层', '0592-2688002', '林志远', '10:00-22:00', 6, '营业中'),
(3, '美界圈集美银泰店', '厦门市集美区同集南路68号银泰百货2层', '0592-2688003', '黄晓雯', '09:30-21:00', 6, '营业中');

INSERT OR IGNORE INTO fa_xing_shi
(id, gong_hao, xing_ming, dian_hua, zhi_ji, shan_chang, men_dian_id,
 ti_cheng, ru_zhi_ri_qi, zhuang_tai, bei_zhu)
VALUES
(1, 'FX001', '周子豪', '13906010001', '总监', '男士精剪,纹理烫,造型', 1, 20.00, '2019-03-12', '在职', '店里的技术负责人'),
(2, 'FX002', '苏晓琳', '13906010002', '高级', '女士修剪,染发,护理', 1, 15.00, '2020-06-08', '在职', NULL),
(3, 'FX003', '陈嘉豪', '13906010003', '中级', '剪发,烫发', 1, 12.00, '2021-09-01', '在职', NULL),
(4, 'FX004', '林雨欣', '13906010004', '初级', '洗护,吹造型', 1, 8.00, '2023-04-18', '在职', '还在带教阶段'),
(5, 'FX005', '吴建国', '13906010005', '总监', '男士精剪,离子烫', 2, 20.00, '2018-11-20', '在职', NULL),
(6, 'FX006', '郑雅芳', '13906010006', '高级', '染发,挑染,护理', 2, 15.00, '2020-02-14', '在职', NULL),
(7, 'FX007', '黄志强', '13906010007', '中级', '数码烫,造型', 2, 12.00, '2022-07-05', '在职', NULL),
(8, 'FX008', '许婉婷', '13906010008', '初级', '洗护,发膜护理', 2, 8.00, '2023-10-09', '休假', '产假中'),
(9, 'FX009', '罗俊杰', '13906010009', '总监', '染发,蛋白矫正', 3, 20.00, '2017-05-16', '在职', NULL),
(10, 'FX010', '谢梦琪', '13906010010', '高级', '女士修剪,造型', 3, 15.00, '2019-12-03', '在职', NULL),
(11, 'FX011', '蔡文斌', '13906010011', '中级', '剪发,烫发,染发', 3, 12.00, '2021-03-22', '在职', NULL),
(12, 'FX012', '叶思彤', '13906010012', '初级', '洗护,吹造型', 3, 8.00, '2024-01-15', '离职', '已办完离职手续');

INSERT OR IGNORE INTO xiang_mu
(id, xiang_mu_bian_ma, xiang_mu_ming, fen_lei, biao_zhun_jia, hui_yuan_jia,
 shi_chang, hao_cai_cheng_ben, zhuang_tai, shuo_ming)
VALUES
(1, 'XM001', '男士精剪', '剪发', 88.00, 68.00, 45, 3.00, '上架', '含洗吹，按顾客脸型修剪'),
(2, 'XM002', '女士修剪', '剪发', 128.00, 98.00, 60, 4.00, '上架', '含洗吹造型'),
(3, 'XM003', '儿童剪发', '剪发', 48.00, 38.00, 30, 2.00, '上架', '12岁以下'),
(4, 'XM004', '刘海修剪', '剪发', 28.00, 20.00, 15, 1.00, '上架', NULL),
(5, 'XM005', '全头染', '染发', 398.00, 328.00, 120, 45.00, '上架', '含染膏与双氧奶'),
(6, 'XM006', '发根补染', '染发', 268.00, 218.00, 90, 28.00, '上架', NULL),
(7, 'XM007', '挑染', '染发', 468.00, 398.00, 150, 52.00, '上架', '含锡纸与染膏'),
(8, 'XM008', '黑油', '染发', 198.00, 158.00, 90, 22.00, '上架', NULL),
(9, 'XM009', '陶瓷烫', '烫发', 598.00, 498.00, 180, 68.00, '上架', NULL),
(10, 'XM010', '数码烫', '烫发', 698.00, 588.00, 210, 75.00, '上架', NULL),
(11, 'XM011', '离子烫', '烫发', 498.00, 418.00, 180, 55.00, '上架', NULL),
(12, 'XM012', '纹理烫', '烫发', 388.00, 318.00, 150, 48.00, '上架', '男士短发常用'),
(13, 'XM013', '深层护理', '护理', 268.00, 218.00, 60, 40.00, '上架', NULL),
(14, 'XM014', '头皮护理', '护理', 198.00, 158.00, 45, 32.00, '上架', NULL),
(15, 'XM015', '蛋白矫正', '护理', 888.00, 768.00, 180, 96.00, '上架', '沙发、自然卷适用'),
(16, 'XM016', '发膜护理', '护理', 158.00, 128.00, 40, 18.00, '上架', NULL),
(17, 'XM017', '日常吹造型', '造型', 68.00, 48.00, 30, 5.00, '上架', NULL),
(18, 'XM018', '新娘造型', '造型', 588.00, 498.00, 120, 30.00, '上架', '含试妆一次'),
(19, 'XM019', '舞台造型', '造型', 388.00, 328.00, 90, 25.00, '上架', NULL),
(20, 'XM020', '男士造型', '造型', 58.00, 38.00, 30, 6.00, '上架', NULL);

INSERT OR IGNORE INTO hui_yuan
(id, ka_hao, xing_ming, dian_hua, deng_ji, yu_e, lei_ji_chong_zhi,
 lei_ji_xiao_fei, men_dian_id, kai_ka_ri_qi, zhuang_tai)
VALUES
(1, 'MJQ100001', '林晓梅', '13806010001', '金卡', 0, 0, 0, 1, '2021-05-12', '正常'),
(2, 'MJQ100002', '陈志强', '13806010002', '银卡', 0, 0, 0, 1, '2022-01-20', '正常'),
(3, 'MJQ100003', '王雅婷', '13806010003', '黑金', 0, 0, 0, 1, '2020-08-03', '正常'),
(4, 'MJQ100004', '李国栋', '13806010004', '普通', 0, 0, 0, 2, '2023-06-15', '正常'),
(5, 'MJQ100005', '张美玲', '13806010005', '金卡', 0, 0, 0, 2, '2021-11-08', '正常'),
(6, 'MJQ100006', '刘海峰', '13806010006', '银卡', 0, 0, 0, 2, '2022-09-12', '正常'),
(7, 'MJQ100007', '赵静怡', '13806010007', '普通', 0, 0, 0, 3, '2023-03-27', '正常'),
(8, 'MJQ100008', '周文博', '13806010008', '金卡', 0, 0, 0, 3, '2021-02-18', '正常'),
(9, 'MJQ100009', '吴丽娟', '13806010009', '银卡', 0, 0, 0, 1, '2022-07-06', '正常'),
(10, 'MJQ100010', '郑凯', '13806010010', '普通', 0, 0, 0, 2, '2023-11-19', '正常'),
(11, 'MJQ100011', '孙倩', '13806010011', '黑金', 0, 0, 0, 3, '2019-12-01', '正常'),
(12, 'MJQ100012', '马超', '13806010012', '银卡', 0, 0, 0, 1, '2022-04-23', '正常'),
(13, 'MJQ100013', '朱婷婷', '13806010013', '普通', 0, 0, 0, 2, '2024-02-14', '正常'),
(14, 'MJQ100014', '胡建国', '13806010014', '金卡', 0, 0, 0, 3, '2020-10-30', '正常'),
(15, 'MJQ100015', '郭晓燕', '13806010015', '银卡', 0, 0, 0, 1, '2021-06-11', '正常'),
(16, 'MJQ100016', '何俊', '13806010016', '普通', 0, 0, 0, 2, '2023-08-08', '正常'),
(17, 'MJQ100017', '高媛', '13806010017', '金卡', 0, 0, 0, 3, '2020-03-05', '正常'),
(18, 'MJQ100018', '罗永强', '13806010018', '银卡', 0, 0, 0, 1, '2022-12-16', '正常'),
(19, 'MJQ100019', '梁雪', '13806010019', '普通', 0, 0, 0, 2, '2024-05-21', '正常'),
(20, 'MJQ100020', '宋佳', '13806010020', '黑金', 0, 0, 0, 1, '2019-07-09', '正常'),
(21, 'MJQ100021', '唐磊', '13806010021', '普通', 0, 0, 0, 3, '2023-09-25', '正常'),
(22, 'MJQ100022', '许文静', '13806010022', '银卡', 0, 0, 0, 1, '2021-10-14', '正常'),
(23, 'MJQ100023', '邓超', '13806010023', '金卡', 0, 0, 0, 2, '2020-05-28', '正常'),
(24, 'MJQ100024', '冯丽', '13806010024', '普通', 0, 0, 0, 3, '2024-01-07', '正常'),
(25, 'MJQ100025', '曹阳', '13806010025', '银卡', 0, 0, 0, 2, '2022-03-19', '正常'),
(26, 'MJQ100026', '彭娟', '13806010026', '普通', 0, 0, 0, 1, '2023-12-02', '正常'),
(27, 'MJQ100027', '曾志伟', '13806010027', '金卡', 0, 0, 0, 3, '2021-01-26', '正常'),
(28, 'MJQ100028', '肖敏', '13806010028', '银卡', 0, 0, 0, 1, '2022-11-11', '正常'),
(29, 'MJQ100029', '田甜', '13806010029', '普通', 0, 0, 0, 2, '2024-04-03', '正常'),
(30, 'MJQ100030', '董浩', '13806010030', '黑金', 0, 0, 0, 3, '2019-03-17', '正常');

INSERT OR IGNORE INTO chong_zhi_jilu
(id, hui_yuan_id, chong_zhi_jin_e, zeng_song_jin_e, zhi_fu_fang_shi,
 cao_zuo_ren, chuang_jian_shi_jian)
VALUES
(1, 1, 3000.00, 150.00, '微信', '前台小刘', datetime('now','localtime','-60 days')),
(2, 2, 1000.00, 30.00, '支付宝', '前台小刘', datetime('now','localtime','-55 days')),
(3, 3, 8000.00, 640.00, '银行卡', '店长陈美华', datetime('now','localtime','-90 days')),
(4, 4, 500.00, 0.00, '现金', '前台小周', datetime('now','localtime','-48 days')),
(5, 5, 2000.00, 100.00, '微信', '前台小周', datetime('now','localtime','-45 days')),
(6, 6, 1500.00, 45.00, '支付宝', '前台小周', datetime('now','localtime','-40 days')),
(7, 7, 800.00, 0.00, '微信', '前台小陈', datetime('now','localtime','-38 days')),
(8, 8, 5000.00, 250.00, '银行卡', '前台小陈', datetime('now','localtime','-35 days')),
(9, 9, 1200.00, 36.00, '微信', '前台小刘', datetime('now','localtime','-33 days')),
(10, 10, 600.00, 0.00, '现金', '前台小周', datetime('now','localtime','-30 days')),
(11, 11, 10000.00, 800.00, '银行卡', '店长黄晓雯', datetime('now','localtime','-80 days')),
(12, 12, 900.00, 27.00, '支付宝', '前台小刘', datetime('now','localtime','-28 days')),
(13, 13, 300.00, 0.00, '微信', '前台小周', datetime('now','localtime','-26 days')),
(14, 14, 2500.00, 125.00, '微信', '前台小陈', datetime('now','localtime','-24 days')),
(15, 15, 1800.00, 54.00, '支付宝', '前台小刘', datetime('now','localtime','-22 days')),
(16, 16, 400.00, 0.00, '现金', '前台小周', datetime('now','localtime','-20 days')),
(17, 17, 3500.00, 175.00, '银行卡', '前台小陈', datetime('now','localtime','-18 days')),
(18, 18, 1100.00, 33.00, '微信', '前台小刘', datetime('now','localtime','-16 days')),
(19, 19, 700.00, 0.00, '支付宝', '前台小周', datetime('now','localtime','-14 days')),
(20, 20, 6000.00, 480.00, '银行卡', '店长陈美华', datetime('now','localtime','-12 days')),
(21, 21, 500.00, 0.00, '现金', '前台小陈', datetime('now','localtime','-11 days')),
(22, 22, 1300.00, 39.00, '微信', '前台小刘', datetime('now','localtime','-10 days')),
(23, 23, 2200.00, 110.00, '支付宝', '前台小周', datetime('now','localtime','-9 days')),
(24, 24, 350.00, 0.00, '微信', '前台小陈', datetime('now','localtime','-8 days')),
(25, 25, 1600.00, 48.00, '银行卡', '前台小周', datetime('now','localtime','-7 days')),
(26, 26, 450.00, 0.00, '现金', '前台小刘', datetime('now','localtime','-6 days')),
(27, 27, 2800.00, 140.00, '微信', '前台小陈', datetime('now','localtime','-5 days')),
(28, 28, 950.00, 28.50, '支付宝', '前台小刘', datetime('now','localtime','-4 days')),
(29, 29, 550.00, 0.00, '微信', '前台小周', datetime('now','localtime','-3 days')),
(30, 30, 12000.00, 960.00, '银行卡', '店长黄晓雯', datetime('now','localtime','-2 days'));

INSERT OR IGNORE INTO hao_cai
(id, hao_cai_bian_ma, ming_cheng, fen_lei, dan_wei, ku_cun, an_quan_ku_cun,
 jin_jia, gong_ying_shang, men_dian_id, zhuang_tai)
VALUES
(1, 'HC001', '染膏-栗棕', '染膏', '支', 26, 10, 45.00, '广州彩艺日化', 1, '正常'),
(2, 'HC002', '染膏-自然黑', '染膏', '支', 8, 10, 38.00, '广州彩艺日化', 1, '正常'),
(3, 'HC003', '双氧奶6%', '染膏', '瓶', 18, 8, 12.00, '广州彩艺日化', 1, '正常'),
(4, 'HC004', '陶瓷烫发水', '烫发水', '套', 12, 5, 68.00, '上海丝源美发用品', 1, '正常'),
(5, 'HC005', '数码烫发水', '烫发水', '套', 9, 4, 75.00, '上海丝源美发用品', 2, '正常'),
(6, 'HC006', '离子烫药水', '烫发水', '套', 3, 5, 55.00, '上海丝源美发用品', 2, '正常'),
(7, 'HC007', '护理精华液', '洗护', '盒', 22, 8, 40.00, '厦门本美商贸', 1, '正常'),
(8, 'HC008', '头皮清洁液', '洗护', '瓶', 11, 6, 32.00, '厦门本美商贸', 2, '正常'),
(9, 'HC009', '洗发水-大桶', '洗护', '桶', 6, 3, 85.00, '厦门本美商贸', 1, '正常'),
(10, 'HC010', '护发素-大桶', '洗护', '桶', 4, 3, 78.00, '厦门本美商贸', 1, '正常'),
(11, 'HC011', '一次性手套', '工具', '盒', 15, 10, 15.00, '厦门恒安劳保', 2, '正常'),
(12, 'HC012', '防水围布', '工具', '件', 20, 8, 25.00, '厦门恒安劳保', 3, '正常'),
(13, 'HC013', '染发刷', '工具', '把', 30, 15, 8.00, '厦门恒安劳保', 3, '正常'),
(14, 'HC014', '锡纸', '工具', '卷', 5, 6, 18.00, '厦门恒安劳保', 3, '正常'),
(15, 'HC015', '定型喷雾', '其他', '瓶', 14, 6, 28.00, '广州彩艺日化', 2, '正常');

INSERT OR IGNORE INTO hao_cai_liu_shui
(id, hao_cai_id, lei_xing, shu_liang, qian_ku_cun, hou_ku_cun,
 guan_lian_gong_dan, cao_zuo_ren, chuang_jian_shi_jian)
VALUES
(1, 1, '入库', 30, 0, 30, NULL, '库管小张', datetime('now','localtime','-35 days')),
(2, 2, '入库', 20, 0, 20, NULL, '库管小张', datetime('now','localtime','-35 days')),
(3, 3, '入库', 24, 0, 24, NULL, '库管小张', datetime('now','localtime','-34 days')),
(4, 4, '入库', 15, 0, 15, NULL, '库管小张', datetime('now','localtime','-33 days')),
(5, 5, '入库', 12, 0, 12, NULL, '库管小李', datetime('now','localtime','-32 days')),
(6, 6, '入库', 10, 0, 10, NULL, '库管小李', datetime('now','localtime','-31 days')),
(7, 7, '入库', 25, 0, 25, NULL, '库管小张', datetime('now','localtime','-30 days')),
(8, 9, '入库', 8, 0, 8, NULL, '库管小张', datetime('now','localtime','-28 days')),
(9, 12, '入库', 24, 0, 24, NULL, '库管小陈', datetime('now','localtime','-26 days')),
(10, 14, '入库', 10, 0, 10, NULL, '库管小陈', datetime('now','localtime','-25 days'));

INSERT OR IGNORE INTO yu_yue
(id, yu_yue_hao, gu_ke_xing_ming, gu_ke_dian_hua, men_dian_id, fa_xing_shi_id,
 xiang_mu_id, gong_wei_hao, yu_yue_shi_jian, yu_ji_shi_chang, zhuang_tai, bei_zhu)
VALUES
(1, 'YY20261202001', '林晓梅', '13806010001', 1, 1, 1, 'A01',
 datetime('now','localtime','+2 hours'), 45, '已确认', '老顾客，习惯短一点'),
(2, 'YY20261202002', '陈志强', '13806010002', 1, 2, 2, 'A02',
 datetime('now','localtime','+3 hours'), 60, '待确认', NULL),
(3, 'YY20261202003', '王雅婷', '13806010003', 1, 2, 5, 'A03',
 datetime('now','localtime','+5 hours'), 120, '已确认', '要栗棕色'),
(4, 'YY20261202004', '李国栋', '13806010004', 2, 5, 1, 'B01',
 datetime('now','localtime','+1 hour'), 45, '已到店', NULL),
(5, 'YY20261202005', '张美玲', '13806010005', 2, 6, 7, 'B02',
 datetime('now','localtime','+4 hours'), 150, '已确认', '挑染亚麻色'),
(6, 'YY20261202006', '刘海峰', '13806010006', 2, 7, 10, 'B03',
 datetime('now','localtime','+26 hours'), 210, '待确认', NULL),
(7, 'YY20261202007', '赵静怡', '13806010007', 3, 9, 15, 'C01',
 datetime('now','localtime','+6 hours'), 180, '已确认', '第一次做蛋白矫正'),
(8, 'YY20261202008', '周文博', '13806010008', 3, 10, 18, 'C02',
 datetime('now','localtime','+28 hours'), 120, '待确认', '婚礼跟妆试妆'),
(9, 'YY20261202009', '吴丽娟', '13806010009', 1, 3, 6, 'A04',
 datetime('now','localtime','+30 hours'), 90, '已确认', NULL),
(10, 'YY20261202010', '郑凯', '13806010010', 2, 5, 20, 'B04',
 datetime('now','localtime','+32 hours'), 30, '待确认', NULL),
(11, 'YY20261202011', '孙倩', '13806010011', 3, 11, 9, 'C03',
 datetime('now','localtime','+50 hours'), 180, '已确认', NULL),
(12, 'YY20261202012', '马超', '13806010012', 1, 1, 12, 'A05',
 datetime('now','localtime','+52 hours'), 150, '待确认', NULL),
(13, 'YY20261202013', '朱婷婷', '13806010013', 2, 6, 13, 'B05',
 datetime('now','localtime','+54 hours'), 60, '已确认', NULL),
(14, 'YY20261202014', '胡建国', '13806010014', 3, 9, 8, 'C04',
 datetime('now','localtime','+56 hours'), 90, '待确认', NULL),
(15, 'YY20261202015', '郭晓燕', '13806010015', 1, 4, 17, 'A06',
 datetime('now','localtime','-3 hours'), 30, '已完成', '已离店');

INSERT OR IGNORE INTO gong_dan
(id, gong_dan_hao, hui_yuan_id, gu_ke_xing_ming, men_dian_id, fa_xing_shi_id,
 yuan_jia_he_ji, zhe_kou, ying_shou, shi_shou, zhi_fu_fang_shi,
 ping_fen, ping_jia, zhuang_tai, kai_dan_shi_jian)
VALUES
(1, 'GD' || strftime('%Y%m%d','now','localtime','-1 day') || '001', 1, '林晓梅', 1, 1, 0, 1.00, 0, 0, '微信', 5, '剪得很利落，下次还找周老师', '已收款', datetime('now','localtime','-1 day')),
(2, 'GD' || strftime('%Y%m%d','now','localtime','-2 days') || '002', NULL, '黄先生', 1, 2, 0, 1.00, 0, 0, '现金', 4, NULL, '已收款', datetime('now','localtime','-2 days')),
(3, 'GD' || strftime('%Y%m%d','now','localtime','-3 days') || '003', 3, '王雅婷', 1, 3, 0, 1.00, 0, 0, '储值卡', 5, '颜色很正，服务也周到', '已收款', datetime('now','localtime','-3 days')),
(4, 'GD' || strftime('%Y%m%d','now','localtime','-4 days') || '004', 4, '李国栋', 1, 4, 0, 0.90, 0, 0, '支付宝', 5, '第一次做蛋白矫正，效果超出预期', '已收款', datetime('now','localtime','-4 days')),
(5, 'GD' || strftime('%Y%m%d','now','localtime','-5 days') || '005', NULL, '小吴', 2, 5, 0, 1.00, 0, 0, '微信', 4, NULL, '已收款', datetime('now','localtime','-5 days')),
(6, 'GD' || strftime('%Y%m%d','now','localtime','-6 days') || '006', 6, '刘海峰', 2, 6, 0, 1.00, 0, 0, '微信', 5, '烫完很自然', '已收款', datetime('now','localtime','-6 days')),
(7, 'GD' || strftime('%Y%m%d','now','localtime','-7 days') || '007', 7, '赵静怡', 2, 7, 0, 1.00, 0, 0, '支付宝', 4, NULL, '已收款', datetime('now','localtime','-7 days')),
(8, 'GD' || strftime('%Y%m%d','now','localtime','-8 days') || '008', NULL, '阿杰', 2, 8, 0, 1.00, 0, 0, '现金', 5, NULL, '已收款', datetime('now','localtime','-8 days')),
(9, 'GD' || strftime('%Y%m%d','now','localtime','-9 days') || '009', 9, '吴丽娟', 3, 9, 0, 1.00, 0, 0, '储值卡', 5, '罗老师手艺没得说', '已收款', datetime('now','localtime','-9 days')),
(10, 'GD' || strftime('%Y%m%d','now','localtime','-10 days') || '010', 10, '郑凯', 3, 10, 0, 1.00, 0, 0, '微信', 4, NULL, '已收款', datetime('now','localtime','-10 days')),
(11, 'GD' || strftime('%Y%m%d','now','localtime','-11 days') || '011', 11, '孙倩', 3, 11, 0, 1.00, 0, 0, '微信', 5, '新娘造型很满意', '已收款', datetime('now','localtime','-11 days')),
(12, 'GD' || strftime('%Y%m%d','now','localtime','-12 days') || '012', NULL, '小林', 3, 12, 0, 1.00, 0, 0, '支付宝', 4, NULL, '已收款', datetime('now','localtime','-12 days')),
(13, 'GD' || strftime('%Y%m%d','now','localtime','-13 days') || '013', 12, '马超', 1, 1, 0, 1.00, 0, 0, '微信', 5, NULL, '已收款', datetime('now','localtime','-13 days')),
(14, 'GD' || strftime('%Y%m%d','now','localtime','-14 days') || '014', 13, '朱婷婷', 2, 5, 0, 1.00, 0, 0, '现金', 4, NULL, '已收款', datetime('now','localtime','-14 days')),
(15, 'GD' || strftime('%Y%m%d','now','localtime','-15 days') || '015', 14, '胡建国', 3, 9, 0, 1.00, 0, 0, '储值卡', 5, '护理做完头发顺很多', '已收款', datetime('now','localtime','-15 days')),
(16, 'GD' || strftime('%Y%m%d','now','localtime','-16 days') || '016', NULL, '小陈', 1, 2, 0, 1.00, 0, 0, '微信', 5, NULL, '已收款', datetime('now','localtime','-16 days')),
(17, 'GD' || strftime('%Y%m%d','now','localtime','-17 days') || '017', 15, '郭晓燕', 1, 3, 0, 1.00, 0, 0, '支付宝', 4, NULL, '已收款', datetime('now','localtime','-17 days')),
(18, 'GD' || strftime('%Y%m%d','now','localtime','-18 days') || '018', 16, '何俊', 2, 6, 0, 1.00, 0, 0, '微信', 4, NULL, '已收款', datetime('now','localtime','-18 days')),
(19, 'GD' || strftime('%Y%m%d','now','localtime','-19 days') || '019', 17, '高媛', 3, 10, 0, 1.00, 0, 0, '银行卡', 5, NULL, '已收款', datetime('now','localtime','-19 days')),
(20, 'GD' || strftime('%Y%m%d','now','localtime','-20 days') || '020', NULL, '老张', 1, 4, 0, 1.00, 0, 0, '现金', 5, NULL, '已收款', datetime('now','localtime','-20 days')),
(21, 'GD' || strftime('%Y%m%d','now','localtime','-21 days') || '021', 18, '罗永强', 1, 2, 0, 1.00, 0, 0, '储值卡', 5, '染得很均匀', '已收款', datetime('now','localtime','-21 days')),
(22, 'GD' || strftime('%Y%m%d','now','localtime','-22 days') || '022', 19, '梁雪', 2, 7, 0, 1.00, 0, 0, '微信', 4, NULL, '已收款', datetime('now','localtime','-22 days')),
(23, 'GD' || strftime('%Y%m%d','now','localtime','-23 days') || '023', 20, '宋佳', 3, 11, 0, 1.00, 0, 0, '微信', 5, '护理加烫发，坐了三个小时值了', '已收款', datetime('now','localtime','-23 days')),
(24, 'GD' || strftime('%Y%m%d','now','localtime','-24 days') || '024', NULL, '小杨', 2, 8, 0, 1.00, 0, 0, '支付宝', 4, NULL, '已收款', datetime('now','localtime','-24 days')),
(25, 'GD' || strftime('%Y%m%d','now','localtime','-25 days') || '025', 21, '唐磊', 1, 3, 0, 1.00, 0, 0, '现金', 4, NULL, '已收款', datetime('now','localtime','-25 days')),
(26, 'GD' || strftime('%Y%m%d','now','localtime','-26 days') || '026', 22, '许文静', 2, 5, 0, 1.00, 0, 0, '微信', 5, NULL, '已收款', datetime('now','localtime','-26 days')),
(27, 'GD' || strftime('%Y%m%d','now','localtime','-27 days') || '027', 23, '邓超', 1, 1, 0, 1.00, 0, 0, '储值卡', 5, '烫完挺好打理', '已收款', datetime('now','localtime','-27 days')),
(28, 'GD' || strftime('%Y%m%d','now','localtime','-28 days') || '028', NULL, '小周', 3, 12, 0, 1.00, 0, 0, '微信', 4, NULL, '已收款', datetime('now','localtime','-28 days')),
(29, 'GD' || strftime('%Y%m%d','now','localtime','-29 days') || '029', 24, '冯丽', 3, 10, 0, 1.00, 0, 0, '支付宝', 5, NULL, '已收款', datetime('now','localtime','-29 days')),
(30, 'GD' || strftime('%Y%m%d','now','localtime','-30 days') || '030', 25, '曹阳', 1, 4, 0, 1.00, 0, 0, '微信', 4, NULL, '已收款', datetime('now','localtime','-30 days')),
(31, 'GD' || strftime('%Y%m%d','now','localtime','-31 days') || '031', 26, '彭娟', 2, 6, 0, 1.00, 0, 0, '储值卡', 5, '新娘造型很精致', '已收款', datetime('now','localtime','-31 days')),
(32, 'GD' || strftime('%Y%m%d','now','localtime','-32 days') || '032', 27, '曾志伟', 3, 9, 0, 1.00, 0, 0, '微信', 4, NULL, '已收款', datetime('now','localtime','-32 days')),
(33, 'GD' || strftime('%Y%m%d','now','localtime','-33 days') || '033', 28, '肖敏', 2, 7, 0, 1.00, 0, 0, '微信', 5, NULL, '已收款', datetime('now','localtime','-33 days')),
(34, 'GD' || strftime('%Y%m%d','now','localtime','-34 days') || '034', NULL, '小赵', 1, 1, 0, 1.00, 0, 0, '现金', 4, NULL, '已收款', datetime('now','localtime','-34 days')),
(35, 'GD' || strftime('%Y%m%d','now','localtime','-35 days') || '035', 29, '田甜', 1, 2, 0, 1.00, 0, 0, '支付宝', 5, NULL, '已收款', datetime('now','localtime','-35 days')),
(36, 'GD' || strftime('%Y%m%d','now','localtime','-36 days') || '036', 30, '董浩', 3, 11, 0, 1.00, 0, 0, '储值卡', 5, '染完很显白', '已收款', datetime('now','localtime','-36 days')),
(37, 'GD' || strftime('%Y%m%d','now','localtime','-37 days') || '037', 2, '陈志强', 1, 3, 0, 1.00, 0, 0, '微信', 4, NULL, '已收款', datetime('now','localtime','-37 days')),
(38, 'GD' || strftime('%Y%m%d','now','localtime','-38 days') || '038', 5, '张美玲', 2, 8, 0, 1.00, 0, 0, '支付宝', 5, NULL, '已收款', datetime('now','localtime','-38 days')),
(39, 'GD' || strftime('%Y%m%d','now','localtime','-39 days') || '039', 8, '周文博', 3, 12, 0, 1.00, 0, 0, '储值卡', 5, '蛋白矫正做完很服帖', '已收款', datetime('now','localtime','-39 days')),
(40, 'GD' || strftime('%Y%m%d','now','localtime','-40 days') || '040', 1, '林晓梅', 1, 1, 0, 1.00, 0, 0, '微信', 3, '修剪得有点短了', '已退单', datetime('now','localtime','-40 days'));

INSERT OR IGNORE INTO gong_dan_xiang_mu
(id, gong_dan_id, xiang_mu_id, xiang_mu_ming, dan_jia, shu_liang, jin_e)
VALUES
(1, 1, 1, '男士精剪', 68.00, 1, 68.00),
(2, 1, 17, '日常吹造型', 48.00, 1, 48.00),
(3, 2, 2, '女士修剪', 128.00, 1, 128.00),
(4, 3, 5, '全头染', 328.00, 1, 328.00),
(5, 4, 15, '蛋白矫正', 768.00, 1, 768.00),
(6, 4, 13, '深层护理', 218.00, 1, 218.00),
(7, 5, 1, '男士精剪', 88.00, 1, 88.00),
(8, 6, 9, '陶瓷烫', 498.00, 1, 498.00),
(9, 7, 7, '挑染', 398.00, 1, 398.00),
(10, 7, 16, '发膜护理', 128.00, 1, 128.00),
(11, 8, 20, '男士造型', 58.00, 1, 58.00),
(12, 9, 10, '数码烫', 588.00, 1, 588.00),
(13, 10, 3, '儿童剪发', 38.00, 1, 38.00),
(14, 11, 18, '新娘造型', 498.00, 1, 498.00),
(15, 12, 2, '女士修剪', 128.00, 1, 128.00),
(16, 13, 6, '发根补染', 218.00, 1, 218.00),
(17, 14, 11, '离子烫', 418.00, 1, 418.00),
(18, 15, 15, '蛋白矫正', 768.00, 1, 768.00),
(19, 15, 14, '头皮护理', 158.00, 1, 158.00),
(20, 16, 4, '刘海修剪', 28.00, 1, 28.00),
(21, 17, 8, '黑油', 158.00, 1, 158.00),
(22, 18, 13, '深层护理', 218.00, 1, 218.00),
(23, 19, 12, '纹理烫', 318.00, 1, 318.00),
(24, 20, 19, '舞台造型', 388.00, 1, 388.00),
(25, 21, 5, '全头染', 328.00, 1, 328.00),
(26, 21, 16, '发膜护理', 128.00, 1, 128.00),
(27, 22, 1, '男士精剪', 68.00, 1, 68.00),
(28, 23, 9, '陶瓷烫', 498.00, 1, 498.00),
(29, 23, 13, '深层护理', 218.00, 1, 218.00),
(30, 24, 17, '日常吹造型', 68.00, 1, 68.00),
(31, 25, 6, '发根补染', 218.00, 1, 218.00),
(32, 25, 4, '刘海修剪', 20.00, 1, 20.00),
(33, 26, 14, '头皮护理', 158.00, 1, 158.00),
(34, 27, 10, '数码烫', 588.00, 1, 588.00),
(35, 27, 15, '蛋白矫正', 768.00, 1, 768.00),
(36, 28, 20, '男士造型', 58.00, 1, 58.00),
(37, 29, 2, '女士修剪', 98.00, 1, 98.00),
(38, 30, 7, '挑染', 398.00, 1, 398.00),
(39, 31, 18, '新娘造型', 498.00, 1, 498.00),
(40, 32, 3, '儿童剪发', 38.00, 1, 38.00),
(41, 33, 11, '离子烫', 418.00, 1, 418.00),
(42, 33, 16, '发膜护理', 128.00, 1, 128.00),
(43, 34, 1, '男士精剪', 88.00, 1, 88.00),
(44, 35, 4, '刘海修剪', 20.00, 1, 20.00),
(45, 36, 5, '全头染', 328.00, 1, 328.00),
(46, 36, 13, '深层护理', 218.00, 1, 218.00),
(47, 37, 13, '深层护理', 218.00, 1, 218.00),
(48, 38, 17, '日常吹造型', 48.00, 1, 48.00),
(49, 39, 15, '蛋白矫正', 768.00, 1, 768.00),
(50, 40, 2, '女士修剪', 98.00, 1, 98.00);

INSERT OR IGNORE INTO gong_dan_hao_cai
(id, gong_dan_id, hao_cai_id, hao_cai_ming, dan_jia, shu_liang, jin_e)
VALUES
(1, 3, 1, '染膏-栗棕', 45.00, 1, 45.00),
(2, 9, 5, '数码烫发水', 75.00, 1, 75.00),
(3, 15, 7, '护理精华液', 40.00, 1, 40.00),
(4, 21, 1, '染膏-栗棕', 45.00, 1, 45.00),
(5, 27, 4, '陶瓷烫发水', 68.00, 1, 68.00),
(6, 31, 1, '染膏-栗棕', 45.00, 1, 45.00),
(7, 36, 1, '染膏-栗棕', 45.00, 1, 45.00),
(8, 39, 7, '护理精华液', 40.00, 1, 40.00);

INSERT OR IGNORE INTO xiao_fei_liu_shui
(id, hui_yuan_id, gong_dan_hao, xiao_fei_jin_e, yu_e_after, chuang_jian_shi_jian)
VALUES
(1, 3, 'GD' || strftime('%Y%m%d','now','localtime','-3 days') || '003', 328.00, 8312.00, datetime('now','localtime','-3 days')),
(2, 9, 'GD' || strftime('%Y%m%d','now','localtime','-9 days') || '009', 588.00, 648.00, datetime('now','localtime','-9 days')),
(3, 14, 'GD' || strftime('%Y%m%d','now','localtime','-15 days') || '015', 926.00, 1699.00, datetime('now','localtime','-15 days')),
(4, 18, 'GD' || strftime('%Y%m%d','now','localtime','-21 days') || '021', 456.00, 677.00, datetime('now','localtime','-21 days')),
(5, 23, 'GD' || strftime('%Y%m%d','now','localtime','-27 days') || '027', 1356.00, 1134.00, datetime('now','localtime','-27 days')),
(6, 26, 'GD' || strftime('%Y%m%d','now','localtime','-31 days') || '031', 498.00, 1278.00, datetime('now','localtime','-31 days')),
(7, 30, 'GD' || strftime('%Y%m%d','now','localtime','-36 days') || '036', 546.00, 204.00, datetime('now','localtime','-36 days')),
(8, 8, 'GD' || strftime('%Y%m%d','now','localtime','-39 days') || '039', 768.00, 4482.00, datetime('now','localtime','-39 days'));

INSERT OR IGNORE INTO xi_tong_pei_zhi
(id, pei_zhi_jian, pei_zhi_ming, pei_zhi_zhi, fen_zu, shuo_ming)
VALUES
(1, 'lian_suo_ming_cheng', '连锁名称', '美界圈', '基础', '打印小票和报表抬头用'),
(2, 'ke_fu_dian_hua', '客服电话', '400-918-6688', '基础', '顾客投诉与咨询统一号码'),
(3, 'ying_ye_kai_shi', '默认营业开始', '09:00', '基础', '新门店默认沿用'),
(4, 'ying_ye_jie_shu', '默认营业结束', '21:30', '基础', '新门店默认沿用'),
(5, 'hui_yuan_ka_qian_zhui', '会员卡前缀', 'MJQ', '会员', '开卡时拼接卡号'),
(6, 'hui_yuan_zhe_kou', '会员折扣系数', '0.90', '会员', '金卡及以上开单默认折扣'),
(7, 'chong_zhi_zui_di', '最低充值金额', '500', '会员', '低于该金额不允许充值'),
(8, 'zeng_song_gui_ze', '充值赠送规则', '银卡3%,金卡5%,黑金8%', '会员', '按会员等级自动计算赠送'),
(9, 'shou_yin_mo_ling', '收银抹零', '1', '收银', '1 表示实收可抹到元'),
(10, 'tui_dan_xian_zhi', '退单时限天数', '7', '收银', '超过时限需店长授权'),
(11, 'da_yin_xiao_piao', '默认打印小票', '是', '收银', '开单成功后自动打印'),
(12, 'yu_yue_jian_ge', '预约间隔分钟', '30', '预约', '同一发型师前后留出的空档'),
(13, 'yu_yue_ti_qian', '最早提前预约', '2小时', '预约', '不接受临时插单以外的即时预约'),
(14, 'qu_xiao_xian_zhi', '取消预约时限', '1小时', '预约', '临近预约时间不允许顾客自行取消'),
(15, 'di_ku_cun_ti_xing', '低库存提醒', '是', '耗材', '首页显示低库存数量'),
(16, 'hao_cai_chu_ku', '开单自动扣耗材', '是', '耗材', '开单选择耗材后自动出库'),
(17, 'ti_cheng_jie_suan_ri', '提成结算日', '每月10日', '收银', '发型师提成统一结算'),
(18, 'bao_biao_mo_ren_tian_shu', '报表默认天数', '30', '基础', '营收统计默认查询范围'),
(19, 'hui_yuan_sheng_ri_ti_xing', '会员生日提醒', '是', '会员', '提前三天在首页提示'),
(20, 'men_dian_gong_wei_shu', '默认工位数', '6', '预约', '新门店默认工位数量');

UPDATE gong_dan
SET yuan_jia_he_ji = COALESCE(
    (SELECT SUM(x.jin_e) FROM gong_dan_xiang_mu x WHERE x.gong_dan_id = gong_dan.id), 0)
WHERE id <= 40;

UPDATE gong_dan
SET ying_shou = ROUND(yuan_jia_he_ji * zhe_kou, 2),
    shi_shou = ROUND(yuan_jia_he_ji * zhe_kou, 2)
WHERE id <= 40;

UPDATE hui_yuan
SET lei_ji_chong_zhi = COALESCE(
    (SELECT SUM(c.chong_zhi_jin_e) FROM chong_zhi_jilu c WHERE c.hui_yuan_id = hui_yuan.id), 0),
    yu_e = COALESCE(
    (SELECT SUM(c.chong_zhi_jin_e + c.zeng_song_jin_e)
     FROM chong_zhi_jilu c WHERE c.hui_yuan_id = hui_yuan.id), 0)
    - COALESCE(
    (SELECT SUM(l.xiao_fei_jin_e) FROM xiao_fei_liu_shui l WHERE l.hui_yuan_id = hui_yuan.id), 0),
    lei_ji_xiao_fei = COALESCE(
    (SELECT SUM(g.shi_shou) FROM gong_dan g
     WHERE g.hui_yuan_id = hui_yuan.id AND g.zhuang_tai = '已收款'), 0);
