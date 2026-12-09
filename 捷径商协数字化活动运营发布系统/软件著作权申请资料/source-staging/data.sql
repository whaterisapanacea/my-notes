-- 初始演示数据，重启重复执行也不会插重
-- 没有唯一约束的表，先把初始数据清掉再插

DELETE FROM fujian WHERE id <= 3;
DELETE FROM canhui WHERE id <= 4;
DELETE FROM baoming WHERE id <= 8;
DELETE FROM moban_field WHERE id <= 14;
DELETE FROM moban WHERE id <= 2;
DELETE FROM huodong WHERE id <= 4;
DELETE FROM tongzhi WHERE id <= 2;
DELETE FROM fenlei WHERE id <= 4;
DELETE FROM sys_session WHERE user_id <= 3;
DELETE FROM sys_user WHERE id <= 3;

INSERT OR IGNORE INTO sys_user (id, username, password_hash, ming_cheng, role, zhuang_tai, last_login, create_time)
VALUES
(1, 'admin', 'd4382cbadb18759d5911051d12d5c67c9154fecd91690c425958775f6eacf112', '系统管理员', '管理员', 1, '2026-12-01 09:12:30', '2026-11-20 10:00:00'),
(2, 'shenhe', 'a557c678453b3261aafb8c863d32859f8bbd811594a2fdd430283b12774586b8', '王审核', '审核员', 1, '2026-12-05 14:03:11', '2026-11-20 10:05:00'),
(3, 'member', '4620f7be140250508aee82bffa2633c7706a00a5bc5291743e7be10320264021', '李会员', '普通会员', 1, NULL, '2026-11-25 16:20:00');

INSERT OR IGNORE INTO fenlei (id, ming_cheng, pai_xu, qiyong, create_time)
VALUES
(1, '年会论坛', 1, 1, '2026-11-20 10:00:00'),
(2, '行业沙龙', 2, 1, '2026-11-20 10:00:00'),
(3, '项目路演', 3, 1, '2026-11-20 10:00:00'),
(4, '专题培训', 4, 1, '2026-11-20 10:00:00');

INSERT OR IGNORE INTO moban (id, ming_cheng, shi_yong_fan_wei, gai_lue, update_time, create_time)
VALUES
(1, '通用报名模板', '全部活动', '姓名、单位、手机、邮箱等常规信息', '2026-11-21 09:00:00', '2026-11-20 10:00:00'),
(2, '单位参会模板', '全部活动', '以单位为主体报名，联系人可多人', '2026-11-22 15:30:00', '2026-11-20 10:00:00');

INSERT OR IGNORE INTO moban_field (id, moban_id, zi_ding_yi_ming_cheng, lei_xing, bi_xu, xu_hao, dan_xuan, xuan_xiang)
VALUES
(1, 1, '职务', '单行文本', 0, 1, NULL, NULL),
(2, 1, '随行人数', '数字', 0, 2, '人', NULL),
(3, 1, '参会意向', '单选', 0, 3, NULL, '现场参会,线上参会'),

(1, 2, '参会人数', '数字', 1, 1, '人', NULL),
(2, 2, '统一社会信用代码', '单行文本', 0, 2, NULL, NULL),
(3, 2, '是否需要发票', '单选', 0, 3, NULL, '需要,不需要'),
(14, 2, '发票抬头', '单行文本', 0, 7, NULL, NULL);

INSERT OR IGNORE INTO huodong (id, ming_cheng, fenlei_id, kaishi_shijian, jieshu_shijian, di_zhi, jianjie, bao_ming_shang_xian, zhuang_tai, publish_time, create_time)
VALUES
(1, '2026年度商协会年会论坛', 1, '2026-12-20 09:00', '2026-12-20 17:30', '市国际会展中心三楼宴会厅', '总结本年度商协会工作，表彰优秀会员单位，发布明年工作计划。', 200, '已发布', '2026-11-25 10:00:00', '2026-11-22 09:00:00'),
(2, '智能制造行业沙龙', 2, '2026-12-28 14:00', '2026-12-28 17:00', '高新区科技大厦12楼会议室', '邀请行业专家分享智能工厂建设经验，会员单位现场交流。', 80, '已发布', '2026-11-28 16:00:00', '2026-11-26 11:00:00'),
(3, '会员单位项目路演对接会', 3, '2026-12-05 09:30', '2026-12-10 17:00', '商协会路演中心', '会员单位项目集中路演，对接资本与渠道资源。', 120, '进行中', '2026-12-01 09:00:00', '2026-11-15 08:30:00'),
(4, '新会员入会专题培训', 4, '2027-01-09 14:00', '2027-01-09 17:00', '商协会培训教室', '面向新入会单位讲解入会流程、会员权益与活动申报方式。', 60, '草稿', NULL, '2026-12-04 10:00:00');

INSERT OR IGNORE INTO baoming (id, huodong_id, xing_ming, dan_wei, shou_ji_phone, you_xiang, zhuang_tai, shen_he_yi_jian, shen_he_ren, shen_he_shijian, ti_jiao_shijian, zi_ding_yi)
VALUES
(1, 1, '张伟', '恒远机械制造有限公司', '13801001234', 'zhangwei@example.com', '通过', NULL, '王审核', '2026-11-26 10:20:00', '2026-11-25 15:30:00', '{"职务":"副总经理","随行人数":"2","参会意向":"现场参会"}'),
(2, 1, '刘芳', '中诚物流集团', '13902005678', NULL, '通过', NULL, '王审核', '2026-11-27 09:10:00', '2026-11-26 11:05:00', '{"职务":"市场经理","随行人数":"1","参会意向":"现场参会"}'),
(3, 2, '陈静', '星辰电子科技有限公司', '13703009988', 'chenjing@example.com', '待审核', NULL, NULL, NULL, '2026-12-01 14:22:00', '{"职务":"技术总监","随行人数":"0","参会意向":"现场参会"}'),
(4, 2, '赵强', '蓝海软件股份公司', '13604007766', NULL, '驳回', '单位信息与报名表填写不一致，请核实后重新提交。', '王审核', '2026-12-02 10:40:00', '2026-11-30 16:50:00', '{"职务":"部门经理","随行人数":"3","参会意向":"现场参会"}'),
(5, 3, '孙丽', '华腾智能装备有限公司', '13505003322', 'sunli@example.com', '通过', NULL, '王审核', '2026-12-02 08:30:00', '2026-12-01 09:45:00', '{"职务":"总经理","随行人数":"1","参会意向":"现场参会"}'),
(6, 3, '周涛', '德昌精密部件厂', '13406005544', NULL, '待审核', NULL, NULL, NULL, '2026-12-03 10:15:00', '{"职务":"厂长","随行人数":"2","参会意向":"现场参会"}'),
(7, 1, '吴敏', '嘉禾食品有限公司', '13307001199', 'wumin@example.com', '待审核', NULL, NULL, NULL, '2026-12-04 09:00:00', '{"职务":"品控主管","随行人数":"0","参会意向":"线上参会"}'),
(8, 2, '郑华', '方正电气有限公司', '13208008877', NULL, '通过', NULL, '王审核', '2026-12-03 11:25:00', '2026-12-02 17:30:00', '{"职务":"销售经理","随行人数":"1","参会意向":"现场参会"}');

INSERT OR IGNORE INTO canhui (id, huodong_id, baoming_id, xing_ming, dan_wei, shou_ji_phone, qian_dao_zhuang_tai, qian_dao_shijian, he_xiao_ren, void_time, create_time)
VALUES
(1, 1, 1, '张伟', '恒远机械制造有限公司', '13801001234', '已签到', '2026-12-20 08:55:00', '王审核', NULL, '2026-11-26 10:20:00'),
(2, 1, 2, '刘芳', '中诚物流集团', '13902005678', '已签到', '2026-12-20 09:02:00', '王审核', NULL, '2026-11-27 09:10:00'),
(3, 3, 5, '孙丽', '华腾智能装备有限公司', '13505003322', '已签到', '2026-12-05 09:20:00', '王审核', NULL, '2026-12-02 08:30:00'),
(4, 3, NULL, '周涛', '德昌精密部件厂', '13406005544', '未签到', NULL, NULL, NULL, '2026-12-03 10:15:00');

INSERT OR IGNORE INTO fujian (id, huodong_id, wen_jian_ming, lei_xing, da_xiao, shang_chuan_ren, upload_time)
VALUES
(1, 1, '年会论坛议程.pdf', 'PDF文档', 358400, 'admin', '2026-11-25 10:05:00'),
(2, 1, '参会回执模板.docx', 'Word文档', 20480, 'admin', '2026-11-25 10:06:00'),
(3, 3, '路演项目手册.pdf', 'PDF文档', 512000, 'shenhe', '2026-12-01 09:10:00');

INSERT OR IGNORE INTO tongzhi (id, biao_ti, nei_rong, tui_song_lei_xing, tui_song_huo_dong_id, tui_song_shijian, zhuang_tai, fa_tiao_ren, create_time)
VALUES
(1, '年会论坛报名提醒', '2026年度商协会年会论坛将于12月20日召开，请有意参加的会员单位于12月15日前完成报名。', '指定活动', 1, '2026-11-26 09:00:00', '已推送', 'admin', '2026-11-26 09:00:00'),
(2, '商协会12月活动预告', '本月共有3场活动开放报名，请关注活动大厅及时报名。', '全部会员', NULL, '2026-12-01 08:30:00', '已推送', 'admin', '2026-12-01 08:30:00');
