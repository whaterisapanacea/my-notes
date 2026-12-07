-- 初始数据：演示账号、审核流程、行业地区字典、示例申请与档案
-- 全部 INSERT OR IGNORE，重启不重复插入

INSERT OR IGNORE INTO sys_user (account, miMa, miMaSalt, xingMing, jiaoSe, zhuangTai, chuangJianShiJian)
VALUES ('admin', '3e8f38d38ea0ccd4015ed2a21f4b937a8c3a1842c608ee7276691d17ade9bfb9', '21232f297a57a5a7', '系统管理员', 'admin', 1, '2026-10-01 09:00:00');

INSERT OR IGNORE INTO sys_user (account, miMa, miMaSalt, xingMing, jiaoSe, zhuangTai, chuangJianShiJian)
VALUES ('shenhe1', '7408858d7836f3545c7b2ce425700e68cc1a934647c71a00598014a5bd0007b6', 'f64b6f8aa4d6898c', '陈审核', 'reviewer', 1, '2026-10-01 09:10:00');

INSERT OR IGNORE INTO sys_user (account, miMa, miMaSalt, xingMing, jiaoSe, zhuangTai, chuangJianShiJian)
VALUES ('shenhe2', '1acebf41a807e5dfd3dff723c4d728f3cf5b42aa07fc8b814ec5c166496d6fab', 'dccc42563beb939a', '刘终审', 'reviewer', 1, '2026-10-01 09:12:00');

INSERT OR IGNORE INTO sys_user (account, miMa, miMaSalt, xingMing, jiaoSe, zhuangTai, chuangJianShiJian)
VALUES ('wangqiang', '2b8f1217022cc572fdbdcef5fc356f492a0c7f8cdf00501b39134f9eda8fe0af', '16b22814b8265517', '王强', 'applicant', 1, '2026-10-05 14:00:00');

INSERT OR IGNORE INTO sys_user (account, miMa, miMaSalt, xingMing, jiaoSe, zhuangTai, chuangJianShiJian)
VALUES ('liuying', '15fa4c0844ed62d3a0380c21893ae98a62d2293b1f6727e7169669a741048c70', '233f748570521c1c', '刘颖', 'applicant', 1, '2026-10-06 10:30:00');

INSERT OR IGNORE INTO sys_user (account, miMa, miMaSalt, xingMing, jiaoSe, zhuangTai, chuangJianShiJian)
VALUES ('zhangwei', '13b6d5e5935aa946cb7f0e96890a8063e39c53e6e8d5b14242a517be13f126b5', '287740f40653c8ff', '张伟', 'applicant', 1, '2026-10-08 16:20:00');

-- 默认三级审核流程：初审陈审核、复审刘终审、终审刘终审
INSERT OR IGNORE INTO shenHe_liuCheng (xuHao, huanJieMingCheng, shenHeRenId, beiZhu)
VALUES (1, '初审', 2, '材料齐全性核对');

INSERT OR IGNORE INTO shenHe_liuCheng (xuHao, huanJieMingCheng, shenHeRenId, beiZhu)
VALUES (2, '复审', 3, '资质与填报内容核对');

INSERT OR IGNORE INTO shenHe_liuCheng (xuHao, huanJieMingCheng, shenHeRenId, beiZhu)
VALUES (3, '终审', 3, '终审决定入驻');

-- 行业字典
INSERT OR IGNORE INTO ziDian_hangYe (hangYeMingCheng, xuHao, beiZhu)
VALUES ('信息技术', 1, '');

INSERT OR IGNORE INTO ziDian_hangYe (hangYeMingCheng, xuHao, beiZhu)
VALUES ('商贸流通', 2, '');

INSERT OR IGNORE INTO ziDian_hangYe (hangYeMingCheng, xuHao, beiZhu)
VALUES ('制造业', 3, '');

INSERT OR IGNORE INTO ziDian_hangYe (hangYeMingCheng, xuHao, beiZhu)
VALUES ('文化创意', 4, '');

INSERT OR IGNORE INTO ziDian_hangYe (hangYeMingCheng, xuHao, beiZhu)
VALUES ('现代农业', 5, '');

-- 地区字典
INSERT OR IGNORE INTO ziDian_diFang (diFangMingCheng, shengFen, shiXian, xuHao, beiZhu)
VALUES ('北京市朝阳区', '北京市', '朝阳区', 1, '');

INSERT OR IGNORE INTO ziDian_diFang (diFangMingCheng, shengFen, shiXian, xuHao, beiZhu)
VALUES ('北京市海淀区', '北京市', '海淀区', 2, '');

INSERT OR IGNORE INTO ziDian_diFang (diFangMingCheng, shengFen, shiXian, xuHao, beiZhu)
VALUES ('上海市浦东新区', '上海市', '浦东新区', 3, '');

INSERT OR IGNORE INTO ziDian_diFang (diFangMingCheng, shengFen, shiXian, xuHao, beiZhu)
VALUES ('广东省深圳市南山区', '广东省', '深圳市', 4, '');

INSERT OR IGNORE INTO ziDian_diFang (diFangMingCheng, shengFen, shiXian, xuHao, beiZhu)
VALUES ('浙江省杭州市西湖区', '浙江省', '杭州市', 5, '');

INSERT OR IGNORE INTO ziDian_diFang (diFangMingCheng, shengFen, shiXian, xuHao, beiZhu)
VALUES ('江苏省南京市玄武区', '江苏省', '南京市', 6, '');

-- 示例申请单：一条已通过并归档、一条审核中、一条待审核、一条已驳回、一条已撤回
INSERT OR IGNORE INTO dengji_dan (danHao, danWeiMingCheng, tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, zhuangTai, tianBaoZhuangTai, tiJiaoRen, tiJiaoShiJian, shenHeJieDuan, guiDangShiJian)
VALUES ('SJ20261120143001', '杭州云图信息技术有限公司', '91330106MA2H3K4L5A', 'qiYe', '信息技术', '浙江省杭州市西湖区', '王强', '13857120001', 'wangqiang@example.com', '专注政务数字化解决方案提供商', 'yiTongGuo', 'yiTianBao', '王强', '2026-11-20 14:30:00', 3, '2026-11-22 16:00:00');

INSERT OR IGNORE INTO dengji_ziLiao (dengjiId, qiYeZiLiao, jiGouZiLiao, tianBaoShiJian)
VALUES (1, '{"zhuCaiZiBen": "1000万元人民币", "jingYingFanWei": "信息技术咨询服务、软件开发、系统集成", "faRen": "王强"}', '{}', '2026-11-20 15:00:00');

INSERT OR IGNORE INTO dengji_dan (danHao, danWeiMingCheng, tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, zhuangTai, tianBaoZhuangTai, tiJiaoRen, tiJiaoShiJian, shenHeJieDuan, guiDangShiJian)
VALUES ('SJ20261128100500', '上海浦东商贸服务有限公司', '91310115MA1K9P8Q79', 'qiYe', '商贸流通', '上海市浦东新区', '刘颖', '13917180002', 'liuying@example.com', '供应链管理与商贸代理服务', 'shenHeZhong', 'yiTianBao', '刘颖', '2026-11-28 10:05:00', 2, NULL);

INSERT OR IGNORE INTO dengji_ziLiao (dengjiId, qiYeZiLiao, jiGouZiLiao, tianBaoShiJian)
VALUES (2, '{"zhuCaiZiBen": "500万元人民币", "jingYingFanWei": "供应链管理、商贸代理", "faRen": "刘颖"}', '{}', '2026-11-28 10:30:00');

INSERT OR IGNORE INTO dengji_dan (danHao, danWeiMingCheng, tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, zhuangTai, tianBaoZhuangTai, tiJiaoRen, tiJiaoShiJian, shenHeJieDuan, guiDangShiJian)
VALUES ('SJ20261202093000', '深圳南山智造科技有限公司', '91440300MA5F2G8H3X', 'qiYe', '制造业', '广东省深圳市南山区', '张伟', '13712340003', 'zhangwei@example.com', '智能装备研发与制造', 'daiShenHe', 'weiTianBao', '张伟', '2026-12-02 09:30:00', 1, NULL);

INSERT OR IGNORE INTO dengji_dan (danHao, danWeiMingCheng, tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, zhuangTai, tianBaoZhuangTai, tiJiaoRen, tiJiaoShiJian, shenHeJieDuan, guiDangShiJian)
VALUES ('SJ20261115083000', '北京朝阳文创工作室', '91110105MA01A2B3CF', 'jiGou', '文化创意', '北京市朝阳区', '王强', '13801065004', '', '社区文化服务与文创产品孵化', 'yiBoHui', 'yiTianBao', '王强', '2026-11-15 08:30:00', 1, NULL);

INSERT OR IGNORE INTO dengji_ziLiao (dengjiId, qiYeZiLiao, jiGouZiLiao, tianBaoShiJian)
VALUES (4, '{}', '{"jiGouXingZhi": "民办非企业单位", "yewuFanWei": "社区文化服务、文创孵化", "zhuGuanDanWei": "朝阳区文旅部门"}', '2026-11-15 09:00:00');

INSERT OR IGNORE INTO dengji_dan (danHao, danWeiMingCheng, tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, zhuangTai, tianBaoZhuangTai, tiJiaoRen, tiJiaoShiJian, shenHeJieDuan, guiDangShiJian)
VALUES ('SJ20261110070000', '南京玄武农业合作社', '91320102MA2B3C4D5T', 'jiGou', '现代农业', '江苏省南京市玄武区', '王强', '13705180005', '', '农产品产销对接与农机服务', 'yiCheHui', 'weiTianBao', '王强', '2026-11-10 07:00:00', 1, NULL);

-- 审核记录：申请单 1 的三个环节
INSERT OR IGNORE INTO shenHe_jieDuan (dengjiId, huanJieXuHao, huanJieMingCheng, shenHeRen, shenHeRenId, shenHeYiJian, jieGuo, boHuiYuanYin, shenHeShiJian)
VALUES (1, 1, '初审', '陈审核', 2, '材料齐全，填报完整', 'tongguo', '', '2026-11-21 10:00:00');

INSERT OR IGNORE INTO shenHe_jieDuan (dengjiId, huanJieXuHao, huanJieMingCheng, shenHeRen, shenHeRenId, shenHeYiJian, jieGuo, boHuiYuanYin, shenHeShiJian)
VALUES (1, 2, '复审', '刘终审', 3, '资质核验无误', 'tongguo', '', '2026-11-22 09:30:00');

INSERT OR IGNORE INTO shenHe_jieDuan (dengjiId, huanJieXuHao, huanJieMingCheng, shenHeRen, shenHeRenId, shenHeYiJian, jieGuo, boHuiYuanYin, shenHeShiJian)
VALUES (1, 3, '终审', '刘终审', 3, '同意入驻，归档至单位资源库', 'tongguo', '', '2026-11-22 16:00:00');

-- 申请单 2 的初审记录
INSERT OR IGNORE INTO shenHe_jieDuan (dengjiId, huanJieXuHao, huanJieMingCheng, shenHeRen, shenHeRenId, shenHeYiJian, jieGuo, boHuiYuanYin, shenHeShiJian)
VALUES (2, 1, '初审', '陈审核', 2, '材料齐全', 'tongguo', '', '2026-11-29 09:00:00');

-- 申请单 4 的驳回记录
INSERT OR IGNORE INTO shenHe_jieDuan (dengjiId, huanJieXuHao, huanJieMingCheng, shenHeRen, shenHeRenId, shenHeYiJian, jieGuo, boHuiYuanYin, shenHeShiJian)
VALUES (4, 1, '初审', '陈审核', 2, '营业执照上传材料模糊，无法辨认', 'bohui', '请重新上传清晰的营业执照扫描件', '2026-11-16 11:20:00');

-- 已归档档案
INSERT OR IGNORE INTO dangAn (dangAnBianHao, danWeiMingCheng, tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, zhuangTai, guiDangShiJian, guanLianDengJiId)
VALUES ('DA20261122160001', '杭州云图信息技术有限公司', '91330106MA2H3K4L5A', 'qiYe', '信息技术', '浙江省杭州市西湖区', '王强', '13857120001', 'wangqiang@example.com', '专注政务数字化解决方案提供商', 'yiRuCun', '2026-11-22 16:00:00', 1);

INSERT OR IGNORE INTO dangAn (dangAnBianHao, danWeiMingCheng, tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, zhuangTai, guiDangShiJian, guanLianDengJiId)
VALUES ('DA20261110100000', '北京海淀科创服务中心', '91110108MA0C1D2E4', 'jiGou', '信息技术', '北京市海淀区', '李慧', '010-82560001', 'lihui@example.com', '科技成果转化与孵化服务', 'yiRuCun', '2026-11-10 10:00:00', NULL);

INSERT OR IGNORE INTO dangAn (dangAnBianHao, danWeiMingCheng, tongYiSheHuiXinYongDaiMa, zhuTiLeiXing, hangYe, guiShuDi, lianXiRen, lianXiDianHua, youXiang, danWeiJieShao, zhuangTai, guiDangShiJian, guanLianDengJiId)
VALUES ('DA20261105140000', '上海闵行商贸有限公司', '91310112MA3D4E5F0', 'qiYe', '商贸流通', '上海市浦东新区', '赵敏', '13817690002', 'zhaomin@example.com', '进出口商贸代理', 'yiTingYong', '2026-11-05 14:00:00', NULL);

-- 变更单示例
INSERT OR IGNORE INTO bianGeng (bianGengBianHao, dangAnId, danWeiMingCheng, bianGengZiDuan, jiuZhi, xinZhi, bianGengYuanYin, zhuangTai, tiJiaoRen, tiJiaoShiJian, shenHeRen, shenHeShiJian)
VALUES ('BG20261125100000', 1, '杭州云图信息技术有限公司', '联系电话', '13857120001', '13957120001', '原号码停用更换', 'yiTongGuo', '王强', '2026-11-25 10:00:00', '陈审核', '2026-11-25 15:00:00');

INSERT OR IGNORE INTO bianGeng (bianGengBianHao, dangAnId, danWeiMingCheng, bianGengZiDuan, jiuZhi, xinZhi, bianGengYuanYin, zhuangTai, tiJiaoRen, tiJiaoShiJian, shenHeRen, shenHeShiJian)
VALUES ('BG20261126160000', 1, '杭州云图信息技术有限公司', '单位简介', '专注政务数字化解决方案提供商', '专注政务数字化解决方案提供商，兼营运维服务', '业务范围扩展', 'daiShenHe', '王强', '2026-11-26 16:00:00', NULL, NULL);

-- 操作日志示例
INSERT OR IGNORE INTO caoZuo_riZhi (caoZuoLeiXing, caoZuoRen, caoZuoRenId, guanLianBianHao, neiRong, caoZuoShiJian)
VALUES ('tianjia', '王强', 4, 'SJ20261120143001', '提交入驻申请：杭州云图信息技术有限公司（企业）', '2026-11-20 14:30:00');

INSERT OR IGNORE INTO caoZuo_riZhi (caoZuoLeiXing, caoZuoRen, caoZuoRenId, guanLianBianHao, neiRong, caoZuoShiJian)
VALUES ('tianbao', '王强', 4, 'SJ20261120143001', '填报企业资料', '2026-11-20 15:00:00');

-- 材料清单模板：企业必传营业执照，机构必传法人证书，资质证书两边都选传
INSERT OR IGNORE INTO caiLiao_qingDan (zhuTiLeiXing, leiXing, leiXingMingCheng, biXiao, beiZhu)
VALUES ('qiYe', 'yyzzzz', '营业执照', 1, '企业必传');

INSERT OR IGNORE INTO caiLiao_qingDan (zhuTiLeiXing, leiXing, leiXingMingCheng, biXiao, beiZhu)
VALUES ('qiYe', 'zzzs', '资质证书', 0, '选传');

INSERT OR IGNORE INTO caiLiao_qingDan (zhuTiLeiXing, leiXing, leiXingMingCheng, biXiao, beiZhu)
VALUES ('jiGou', 'frzz', '法人证书', 1, '机构必传');

INSERT OR IGNORE INTO caiLiao_qingDan (zhuTiLeiXing, leiXing, leiXingMingCheng, biXiao, beiZhu)
VALUES ('jiGou', 'zzzs', '资质证书', 0, '选传');

INSERT OR IGNORE INTO caoZuo_riZhi (caoZuoLeiXing, caoZuoRen, caoZuoRenId, guanLianBianHao, neiRong, caoZuoShiJian)
VALUES ('tongguohuan', '陈审核', 2, 'SJ20261120143001', '初审通过，流转到 复审', '2026-11-21 10:00:00');

INSERT OR IGNORE INTO caoZuo_riZhi (caoZuoLeiXing, caoZuoRen, caoZuoRenId, guanLianBianHao, neiRong, caoZuoShiJian)
VALUES ('guidang', '刘终审', 3, 'SJ20261120143001', '终审通过，自动归档为档案 DA20261122160001', '2026-11-22 16:00:00');

INSERT OR IGNORE INTO caoZuo_riZhi (caoZuoLeiXing, caoZuoRen, caoZuoRenId, guanLianBianHao, neiRong, caoZuoShiJian)
VALUES ('biangengshenhe', '陈审核', 2, 'BG20261125100000', '变更单通过：杭州云图信息技术有限公司 的联系电话', '2026-11-25 15:00:00');

INSERT OR IGNORE INTO caoZuo_riZhi (caoZuoLeiXing, caoZuoRen, caoZuoRenId, guanLianBianHao, neiRong, caoZuoShiJian)
VALUES ('tingyong', '系统管理员', 1, 'DA20261105140000', '停用档案：上海闵行商贸有限公司', '2026-11-28 09:00:00');
