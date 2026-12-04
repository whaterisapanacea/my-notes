package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunJiHua 学习计划列表，带学员名
func ChaXunJiHua(xueShengID int, mingCheng, zhuangTai string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND j.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if mingCheng != "" {
		where += " AND j.ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	if zhuangTai != "" {
		where += " AND j.zhuang_tai=?"
		arg = append(arg, zhuangTai)
	}
	n, err := ChaXunYiXing("jihua j", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT j.id, j.xue_sheng_id, j.ming_cheng, j.qi_shi, j.zhi_jie,"+
		" j.miao_shu, j.jin_du, j.zhuang_tai, x.ming_cheng FROM jihua j"+
		" LEFT JOIN xuesheng x ON x.id=j.xue_sheng_id WHERE " +
		where + " ORDER BY j.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// DaoJiHua 按 id 查计划
func DaoJiHua(id int) (*model.JiHua, error) {
	var (
		xsID   int
		ming   string
		qi     string
		zhi    string
		miao   string
		jindu  int
		zt     string
	)
	err := DB.QueryRow(
		"SELECT xue_sheng_id, ming_cheng, qi_shi, zhi_jie, miao_shu,"+
			" jin_du, zhuang_tai FROM jihua WHERE id=?", id).
		Scan(&xsID, &ming, &qi, &zhi, &miao, &jindu, &zt)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.JiHua{
		ID: id, XueShengID: xsID, MingCheng: ming,
		QiShi: qi, ZhiJie: zhi, MiaoShu: miao,
		JinDu: jindu, ZhuangTai: zt,
	}, nil
}

// TianJiaJiHua 新增计划
func TianJiaJiHua(j model.JiHua) (int, error) {
	if j.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if j.MingCheng == "" {
		return 0, fmt.Errorf("计划名称不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO jihua (xue_sheng_id, ming_cheng, qi_shi, zhi_jie,"+
			" miao_shu, jin_du, zhuang_tai) VALUES (?,?,?,?,?,?,?)",
		j.XueShengID, j.MingCheng, j.QiShi, j.ZhiJie,
		j.MiaoShu, j.JinDu, j.ZhuangTai)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiJiHua 修改计划
func GaiGaiJiHua(j model.JiHua) error {
	if j.ID <= 0 {
		return fmt.Errorf("要改的计划不存在")
	}
	_, err := DB.Exec(
		"UPDATE jihua SET xue_sheng_id=?, ming_cheng=?, qi_shi=?, zhi_jie=?,"+
			" miao_shu=?, jin_du=?, zhuang_tai=? WHERE id=?",
		j.XueShengID, j.MingCheng, j.QiShi, j.ZhiJie,
		j.MiaoShu, j.JinDu, j.ZhuangTai, j.ID)
	return err
}

// ShanChuJiHua 删计划
func ShanChuJiHua(id int) error {
	if id <= 0 {
		return fmt.Errorf("计划编号不对")
	}
	_, err := DB.Exec("DELETE FROM jihua WHERE id=?", id)
	return err
}

// ChaXunShiChang 时长记录列表，带学员名与课程名
func ChaXunShiChang(xueShengID, keChengID int, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND s.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if keChengID > 0 {
		where += " AND s.ke_cheng_id=?"
		arg = append(arg, keChengID)
	}
	n, err := ChaXunYiXing("shichang s", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT s.id, s.xue_sheng_id, s.ke_cheng_id, s.shi_chang, s.ri_qi,"+
		" x.ming_cheng, c.ming_cheng AS ke_ming FROM shichang s"+
		" LEFT JOIN xuesheng x ON x.id=s.xue_sheng_id"+
		" LEFT JOIN kecheng c ON c.id=s.ke_cheng_id WHERE " +
		where + " ORDER BY s.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// TianJiaShiChang 新增时长记录
func TianJiaShiChang(s model.ShiChang) (int, error) {
	if s.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if s.KeChengID <= 0 {
		return 0, fmt.Errorf("先选一个课程")
	}
	if s.ShiChang <= 0 {
		return 0, fmt.Errorf("学习时长要大于0")
	}
	res, err := DB.Exec(
		"INSERT INTO shichang (xue_sheng_id, ke_cheng_id, shi_chang, ri_qi)"+
			" VALUES (?,?,?,?)",
		s.XueShengID, s.KeChengID, s.ShiChang, s.RiQi)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiShiChang 修改时长记录
func GaiGaiShiChang(s model.ShiChang) error {
	if s.ID <= 0 {
		return fmt.Errorf("要改的时长记录不存在")
	}
	_, err := DB.Exec(
		"UPDATE shichang SET xue_sheng_id=?, ke_cheng_id=?, shi_chang=?,"+
			" ri_qi=? WHERE id=?",
		s.XueShengID, s.KeChengID, s.ShiChang, s.RiQi, s.ID)
	return err
}

// ShanChuShiChang 删时长记录
func ShanChuShiChang(id int) error {
	if id <= 0 {
		return fmt.Errorf("时长记录编号不对")
	}
	_, err := DB.Exec("DELETE FROM shichang WHERE id=?", id)
	return err
}

// TongJiShiChang 按时长统计：总时长、天数、日均
func TongJiShiChang(xueShengID int) (*model.ShiChangTongJi, error) {
	var (
		zong   float64
		riQiShu int
	)
	err := DB.QueryRow(
		"SELECT IFNULL(SUM(s.shi_chang),0), COUNT(DISTINCT s.ri_qi)"+
			" FROM shichang s WHERE s.xue_sheng_id=?",
		xueShengID).Scan(&zong, &riQiShu)
	if err != nil {
		return nil, err
	}
	riJun := 0.0
	if riQiShu > 0 {
		riJun = zong / float64(riQiShu)
	}
	return &model.ShiChangTongJi{
		XueShengID: xueShengID, ZongShiChang: zong,
		RiJunShiChang: riJun, RiQiShu: riQiShu,
	}, nil
}

// ChaXunMuBiao 阶段目标列表，达成度后端算好
func ChaXunMuBiao(xueShengID int, mingCheng string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND m.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if mingCheng != "" {
		where += " AND m.ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	n, err := ChaXunYiXing("mubiao m", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT m.id, m.xue_sheng_id, m.ming_cheng, m.jie_duan, m.zhi_biao,"+
		" m.mu_biao_zhi, m.dang_qian_zhi, x.ming_cheng, m.ming_cheng AS mu_ming FROM mubiao m"+
		" LEFT JOIN xuesheng x ON x.id=m.xue_sheng_id WHERE " +
		where + " ORDER BY m.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	// 达成度算好塞进去
	for _, r := range rows {
		muZhi := toF(r["mu_biao_zhi"])
		dang := toF(r["dang_qian_zhi"])
		dc := 0.0
		if muZhi > 0 {
			dc = dang / muZhi * 100
			if dc > 100 {
				dc = 100
			}
		}
		r["da_cheng_du"] = dc
		r["huo_de_le"] = dc >= 100
	}
	return rows, n, err
}

// DaoMuBiao 按 id 查目标
func DaoMuBiao(id int) (*model.MuBiao, error) {
	var (
		xsID  int
		ming  string
		jd    string
		zb    string
		muZhi float64
		dang  float64
	)
	err := DB.QueryRow(
		"SELECT xue_sheng_id, ming_cheng, jie_duan, zhi_biao,"+
			" mu_biao_zhi, dang_qian_zhi FROM mubiao WHERE id=?", id).
		Scan(&xsID, &ming, &jd, &zb, &muZhi, &dang)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.MuBiao{
		ID: id, XueShengID: xsID, MingCheng: ming,
		JieDuan: jd, ZhiBiao: zb, MuBiaoZhi: muZhi, DangQianZhi: dang,
	}, nil
}

// TianJiaMuBiao 新增目标
func TianJiaMuBiao(m model.MuBiao) (int, error) {
	if m.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if m.MingCheng == "" {
		return 0, fmt.Errorf("目标名称不能为空")
	}
	if m.MuBiaoZhi <= 0 {
		return 0, fmt.Errorf("目标值要大于0")
	}
	res, err := DB.Exec(
		"INSERT INTO mubiao (xue_sheng_id, ming_cheng, jie_duan, zhi_biao,"+
			" mu_biao_zhi, dang_qian_zhi) VALUES (?,?,?,?,?,?)",
		m.XueShengID, m.MingCheng, m.JieDuan, m.ZhiBiao,
		m.MuBiaoZhi, m.DangQianZhi)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiMuBiao 修改目标
func GaiGaiMuBiao(m model.MuBiao) error {
	if m.ID <= 0 {
		return fmt.Errorf("要改的目标不存在")
	}
	_, err := DB.Exec(
		"UPDATE mubiao SET xue_sheng_id=?, ming_cheng=?, jie_duan=?, zhi_biao=?,"+
			" mu_biao_zhi=?, dang_qian_zhi=? WHERE id=?",
		m.XueShengID, m.MingCheng, m.JieDuan, m.ZhiBiao,
		m.MuBiaoZhi, m.DangQianZhi, m.ID)
	return err
}

// ShanChuMuBiao 删目标
func ShanChuMuBiao(id int) error {
	if id <= 0 {
		return fmt.Errorf("目标编号不对")
	}
	_, err := DB.Exec("DELETE FROM mubiao WHERE id=?", id)
	return err
}

