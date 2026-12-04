package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunKeCheng 课程列表
func ChaXunKeCheng(mingCheng, leiXing, zhuangTai string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if mingCheng != "" {
		where += " AND ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	if leiXing != "" {
		where += " AND lei_xing=?"
		arg = append(arg, leiXing)
	}
	if zhuangTai != "" {
		where += " AND zhuang_tai=?"
		arg = append(arg, zhuangTai)
	}
	n, err := ChaXunYiXing("kecheng", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT id, ming_cheng, lei_xing, ren_dao, shi_jian, di_fang, zhuang_tai"+
		" FROM kecheng WHERE " + where + " ORDER BY id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// DaoKeCheng 按 id 查课程
func DaoKeCheng(id int) (*model.KeCheng, error) {
	var (
		ming, lei, dao, sj, df, zt string
	)
	err := DB.QueryRow(
		"SELECT ming_cheng, lei_xing, ren_dao, shi_jian, di_fang, zhuang_tai"+
			" FROM kecheng WHERE id=?", id).
		Scan(&ming, &lei, &dao, &sj, &df, &zt)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.KeCheng{
		ID: id, MingCheng: ming, LeiXing: lei, RenDao: dao,
		ShiJian: sj, DiFang: df, ZhuangTai: zt,
	}, nil
}

// QuanBuKeCheng 全部课程，下拉框用
func QuanBuKeCheng() ([]model.KeCheng, error) {
	rows, err := QuanBuChaXun(
		"SELECT id, ming_cheng, lei_xing, ren_dao, shi_jian, di_fang, zhuang_tai"+
			" FROM kecheng ORDER BY id", nil)
	if err != nil {
		return nil, err
	}
	out := make([]model.KeCheng, 0, len(rows))
	for _, r := range rows {
		out = append(out, model.KeCheng{
			ID: toI(r["id"]), MingCheng: toS(r["ming_cheng"]),
			LeiXing: toS(r["lei_xing"]), RenDao: toS(r["ren_dao"]),
			ShiJian: toS(r["shi_jian"]), DiFang: toS(r["di_fang"]),
			ZhuangTai: toS(r["zhuang_tai"]),
		})
	}
	return out, nil
}

// TianJiaKeCheng 新增课程
func TianJiaKeCheng(k model.KeCheng) (int, error) {
	if k.MingCheng == "" {
		return 0, fmt.Errorf("课程名不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO kecheng (ming_cheng, lei_xing, ren_dao, shi_jian, di_fang, zhuang_tai)"+
			" VALUES (?,?,?,?,?,?)",
		k.MingCheng, k.LeiXing, k.RenDao, k.ShiJian, k.DiFang, k.ZhuangTai)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiKeCheng 修改课程
func GaiGaiKeCheng(k model.KeCheng) error {
	if k.ID <= 0 {
		return fmt.Errorf("要改的课程不存在")
	}
	_, err := DB.Exec(
		"UPDATE kecheng SET ming_cheng=?, lei_xing=?, ren_dao=?, shi_jian=?, di_fang=?,"+
			" zhuang_tai=? WHERE id=?",
		k.MingCheng, k.LeiXing, k.RenDao, k.ShiJian, k.DiFang, k.ZhuangTai, k.ID)
	return err
}

// ShanChuKeCheng 删课程，课表提醒作业还挂着就拦住
func ShanChuKeCheng(id int) error {
	if id <= 0 {
		return fmt.Errorf("课程编号不对")
	}
	for _, biao := range []string{"kebiao", "rangxing", "zuoye", "lianxi", "shichang"} {
		var n int
		if err := DB.QueryRow(
			"SELECT COUNT(*) FROM "+biao+" WHERE ke_cheng_id=?", id).
			Scan(&n); err != nil {
			return err
		}
		if n > 0 {
			return fmt.Errorf(
				"课程还有%s数据挂着，先清掉再来删", biao)
		}
	}
	_, err := DB.Exec("DELETE FROM kecheng WHERE id=?", id)
	return err
}

// ChaXunKeBiao 课表列表，带课程名方便看
func ChaXunKeBiao(keChengID int, xingQi string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if keChengID > 0 {
		where += " AND k.ke_cheng_id=?"
		arg = append(arg, keChengID)
	}
	if xingQi != "" {
		where += " AND k.xing_qi=?"
		arg = append(arg, xingQi)
	}
	n, err := ChaXunYiXing("kebiao k", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT k.id, k.ke_cheng_id, k.xing_qi, k.jie_ci, k.jiao_shi,"+
		" c.ming_cheng, c.lei_xing, c.ren_dao FROM kebiao k"+
		" LEFT JOIN kecheng c ON c.id=k.ke_cheng_id WHERE " +
		where + " ORDER BY k.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// TianJiaKeBiao 新增课表条目
func TianJiaKeBiao(k model.KeBiao) (int, error) {
	if k.KeChengID <= 0 {
		return 0, fmt.Errorf("先选一个课程")
	}
	if k.XingQi == "" {
		return 0, fmt.Errorf("星期不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO kebiao (ke_cheng_id, xing_qi, jie_ci, jiao_shi)"+
			" VALUES (?,?,?,?)",
		k.KeChengID, k.XingQi, k.JieCi, k.JiaoShi)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiKeBiao 修改课表条目
func GaiGaiKeBiao(k model.KeBiao) error {
	if k.ID <= 0 {
		return fmt.Errorf("要改的课表条目不存在")
	}
	_, err := DB.Exec(
		"UPDATE kebiao SET ke_cheng_id=?, xing_qi=?, jie_ci=?, jiao_shi=? WHERE id=?",
		k.KeChengID, k.XingQi, k.JieCi, k.JiaoShi, k.ID)
	return err
}

// ShanChuKeBiao 删课表条目，上课提醒还挂着就拦住
func ShanChuKeBiao(id int) error {
	if id <= 0 {
		return fmt.Errorf("课表条目编号不对")
	}
	var n int
	if err := DB.QueryRow(
		"SELECT COUNT(*) FROM rangxing WHERE ke_cheng_id"+
			" IN (SELECT ke_cheng_id FROM kebiao WHERE id=?)", id).
		Scan(&n); err != nil {
		return err
	}
	if n > 0 {
		return fmt.Errorf("这条课还挂着上课提醒，先处理提醒再来删")
	}
	_, err := DB.Exec("DELETE FROM kebiao WHERE id=?", id)
	return err
}

// ChaXunRangXing 提醒列表，带课程名
func ChaXunRangXing(keChengID int, zhuangTai string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if keChengID > 0 {
		where += " AND r.ke_cheng_id=?"
		arg = append(arg, keChengID)
	}
	if zhuangTai != "" {
		where += " AND r.zhuang_tai=?"
		arg = append(arg, zhuangTai)
	}
	n, err := ChaXunYiXing("rangxing r", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT r.id, r.ke_cheng_id, r.shi_jian, r.fang_shi, r.zhuang_tai,"+
		" c.ming_cheng FROM rangxing r"+
		" LEFT JOIN kecheng c ON c.id=r.ke_cheng_id WHERE " +
		where + " ORDER BY r.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// TianJiaRangXing 新增提醒
func TianJiaRangXing(r model.RangXing) (int, error) {
	if r.KeChengID <= 0 {
		return 0, fmt.Errorf("先选一个课程")
	}
	if r.ShiJian == "" {
		return 0, fmt.Errorf("提醒时间不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO rangxing (ke_cheng_id, shi_jian, fang_shi, zhuang_tai)"+
			" VALUES (?,?,?,?)",
		r.KeChengID, r.ShiJian, r.FangShi, r.ZhuangTai)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiRangXing 修改提醒
func GaiGaiRangXing(r model.RangXing) error {
	if r.ID <= 0 {
		return fmt.Errorf("要改的提醒不存在")
	}
	_, err := DB.Exec(
		"UPDATE rangxing SET ke_cheng_id=?, shi_jian=?, fang_shi=?, zhuang_tai=?"+
			" WHERE id=?",
		r.KeChengID, r.ShiJian, r.FangShi, r.ZhuangTai, r.ID)
	return err
}

// ShanChuRangXing 删提醒
func ShanChuRangXing(id int) error {
	if id <= 0 {
		return fmt.Errorf("提醒编号不对")
	}
	_, err := DB.Exec("DELETE FROM rangxing WHERE id=?", id)
	return err
}

// ChaXunZuoYe 作业列表，带课程名
func ChaXunZuoYe(keChengID int, zhuangTai string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if keChengID > 0 {
		where += " AND z.ke_cheng_id=?"
		arg = append(arg, keChengID)
	}
	if zhuangTai != "" {
		where += " AND z.zhuang_tai=?"
		arg = append(arg, zhuangTai)
	}
	n, err := ChaXunYiXing("zuoye z", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT z.id, z.ke_cheng_id, z.ming_cheng, z.bu_shu_ri_qi,"+
		" z.jie_zhi_ri_qi, z.zhuang_tai, c.ming_cheng AS ke_ming FROM zuoye z"+
		" LEFT JOIN kecheng c ON c.id=z.ke_cheng_id WHERE " +
		where + " ORDER BY z.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// TianJiaZuoYe 新增作业
func TianJiaZuoYe(z model.ZuoYe) (int, error) {
	if z.KeChengID <= 0 {
		return 0, fmt.Errorf("先选一个课程")
	}
	if z.MingCheng == "" {
		return 0, fmt.Errorf("作业名称不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO zuoye (ke_cheng_id, ming_cheng, bu_shu_ri_qi,"+
			" jie_zhi_ri_qi, zhuang_tai) VALUES (?,?,?,?,?)",
		z.KeChengID, z.MingCheng, z.BuShuRiQi, z.JieZhiRiQi, z.ZhuangTai)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiZuoYe 修改作业
func GaiGaiZuoYe(z model.ZuoYe) error {
	if z.ID <= 0 {
		return fmt.Errorf("要改的作业不存在")
	}
	_, err := DB.Exec(
		"UPDATE zuoye SET ke_cheng_id=?, ming_cheng=?, bu_shu_ri_qi=?,"+
			" jie_zhi_ri_qi=?, zhuang_tai=? WHERE id=?",
		z.KeChengID, z.MingCheng, z.BuShuRiQi, z.JieZhiRiQi, z.ZhuangTai, z.ID)
	return err
}

// ShanChuZuoYe 删作业
func ShanChuZuoYe(id int) error {
	if id <= 0 {
		return fmt.Errorf("作业编号不对")
	}
	_, err := DB.Exec("DELETE FROM zuoye WHERE id=?", id)
	return err
}

// ChaXunLianXi 练习记录列表，带课程名
func ChaXunLianXi(keChengID int, leiXing string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if keChengID > 0 {
		where += " AND l.ke_cheng_id=?"
		arg = append(arg, keChengID)
	}
	if leiXing != "" {
		where += " AND l.lei_xing=?"
		arg = append(arg, leiXing)
	}
	n, err := ChaXunYiXing("lianxi l", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT l.id, l.ke_cheng_id, l.lei_xing, l.shi_chang, l.de_fen,"+
		" l.ri_qi, c.ming_cheng FROM lianxi l"+
		" LEFT JOIN kecheng c ON c.id=l.ke_cheng_id WHERE " +
		where + " ORDER BY l.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// TianJiaLianXi 新增练习记录
func TianJiaLianXi(l model.LianXi) (int, error) {
	if l.KeChengID <= 0 {
		return 0, fmt.Errorf("先选一个课程")
	}
	if l.ShiChang < 0 {
		return 0, fmt.Errorf("练习时长不能是负数")
	}
	res, err := DB.Exec(
		"INSERT INTO lianxi (ke_cheng_id, lei_xing, shi_chang, de_fen, ri_qi)"+
			" VALUES (?,?,?,?,?)",
		l.KeChengID, l.LeiXing, l.ShiChang, l.DeFen, l.RiQi)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiLianXi 修改练习记录
func GaiGaiLianXi(l model.LianXi) error {
	if l.ID <= 0 {
		return fmt.Errorf("要改的练习记录不存在")
	}
	_, err := DB.Exec(
		"UPDATE lianxi SET ke_cheng_id=?, lei_xing=?, shi_chang=?, de_fen=?,"+
			" ri_qi=? WHERE id=?",
		l.KeChengID, l.LeiXing, l.ShiChang, l.DeFen, l.RiQi, l.ID)
	return err
}

// ShanChuLianXi 删练习记录
func ShanChuLianXi(id int) error {
	if id <= 0 {
		return fmt.Errorf("练习记录编号不对")
	}
	_, err := DB.Exec("DELETE FROM lianxi WHERE id=?", id)
	return err
}
