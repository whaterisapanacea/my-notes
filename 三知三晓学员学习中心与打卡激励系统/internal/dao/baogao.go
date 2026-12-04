package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunBaoGao 学习报告列表，带学员名与周期小结
func ChaXunBaoGao(xueShengID int, zhouQi string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND b.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if zhouQi != "" {
		where += " AND b.zhou_qi=?"
		arg = append(arg, zhouQi)
	}
	n, err := ChaXunYiXing("baogao b", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT b.id, b.xue_sheng_id, b.zhou_qi, b.sheng_cheng_ri_qi,"+
		" b.tui_song_status, x.ming_cheng FROM baogao b"+
		" LEFT JOIN xuesheng x ON x.id=b.xue_sheng_id WHERE " +
		where + " ORDER BY b.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	for _, r := range rows {
		xsID := toI(r["xue_sheng_id"])
		xc, e := BaoGaoXiaoGuo(xsID, toS(r["zhou_qi"]))
		if e == nil {
			r["xiao_gu"] = xc
		}
	}
	return rows, n, err
}

// DaoBaoGao 按 id 查报告
func DaoBaoGao(id int) (*model.BaoGao, error) {
	var (
		xsID  int
		zq    string
		scrq  string
		zt    string
	)
	err := DB.QueryRow(
		"SELECT xue_sheng_id, zhou_qi, sheng_cheng_ri_qi, tui_song_status"+
			" FROM baogao WHERE id=?", id).
		Scan(&xsID, &zq, &scrq, &zt)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.BaoGao{
		ID: id, XueShengID: xsID, ZhouQi: zq,
		ShengChengRiQi: scrq, TuiSongStatus: zt,
	}, nil
}

// TianJiaBaoGao 新增报告
func TianJiaBaoGao(b model.BaoGao) (int, error) {
	if b.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if b.ZhouQi == "" {
		return 0, fmt.Errorf("报告周期不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO baogao (xue_sheng_id, zhou_qi, sheng_cheng_ri_qi,"+
			" tui_song_status) VALUES (?,?,?,?)",
		b.XueShengID, b.ZhouQi, b.ShengChengRiQi, b.TuiSongStatus)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiBaoGao 修改报告
func GaiGaiBaoGao(b model.BaoGao) error {
	if b.ID <= 0 {
		return fmt.Errorf("要改的报告不存在")
	}
	_, err := DB.Exec(
		"UPDATE baogao SET xue_sheng_id=?, zhou_qi=?, sheng_cheng_ri_qi=?,"+
			" tui_song_status=? WHERE id=?",
		b.XueShengID, b.ZhouQi, b.ShengChengRiQi, b.TuiSongStatus, b.ID)
	return err
}

// ShanChuBaoGao 删报告
func ShanChuBaoGao(id int) error {
	if id <= 0 {
		return fmt.Errorf("报告编号不对")
	}
	_, err := DB.Exec("DELETE FROM baogao WHERE id=?", id)
	return err
}

// TuiSongBaoGao 推送报告，改状态
func TuiSongBaoGao(id int) error {
	if id <= 0 {
		return fmt.Errorf("报告编号不对")
	}
	res, err := DB.Exec(
		"UPDATE baogao SET tui_song_status='已推送' WHERE id=?", id)
	if err != nil {
		return err
	}
	if n, _ := res.RowsAffected(); n == 0 {
		return fmt.Errorf("报告不存在")
	}
	return nil
}

// BaoGaoXiaoGuo 算某学员某周期的报告小结
func BaoGaoXiaoGuo(xueShengID int, zhouQi string) (string, error) {
	// 周期格式约定为 2026-11-13~2026-11-19 这种
	kaiShi := zhouQi
	jieShu := ""
	for i := 0; i < len(zhouQi); i++ {
		if zhouQi[i] == '~' {
			kaiShi = zhouQi[:i]
			jieShu = zhouQi[i+1:]
			break
		}
	}
	if jieShu == "" {
		return "周期格式要写成 起~止", nil
	}
	var (
		qiandaoTianShu int
		zongShiChang   float64
		zuoyeWanCheng  int
		zuoyeZongShu   int
	)
	var (
		riQiShu   int
		shangSum  float64
		zuoyeAll  int
		zuoyeDone int
	)
	_ = DB.QueryRow(
		"SELECT COUNT(*), IFNULL(SUM(s.shi_chang),0) FROM qiandao q"+
			" LEFT JOIN shichang s ON s.xue_sheng_id=q.xue_sheng_id AND s.ri_qi BETWEEN ? AND ?"+
			" WHERE q.xue_sheng_id=? AND q.ri_qi BETWEEN ? AND ?",
		kaiShi, jieShu, xueShengID, kaiShi, jieShu).
		Scan(&riQiShu, &shangSum)
	qiandaoTianShu = riQiShu
	zongShiChang = shangSum
	_ = DB.QueryRow(
		"SELECT COUNT(*), SUM(CASE WHEN zhuang_tai='已完成' THEN 1 ELSE 0 END)"+
			" FROM zuoye WHERE ke_cheng_id IN"+
			" (SELECT id FROM kecheng) AND bu_shu_ri_qi BETWEEN ? AND ?",
		kaiShi, jieShu).Scan(&zuoyeAll, &zuoyeDone)
	zuoyeZongShu = zuoyeAll
	zuoyeWanCheng = zuoyeDone
	acct, err := DaoJiFenAccount(xueShengID)
	if err != nil {
		return "", err
	}
	dang := 0
	if acct != nil {
		dang = acct.DangQian
	}
	zh, err := DaoChengZhang(xueShengID)
	if err != nil {
		return "", err
	}
	return fmt.Sprintf("签到%d天，学习%.0f分钟，作业完成%d/%d，积分%d，等级%s",
		qiandaoTianShu, zongShiChang, zuoyeWanCheng,
		zuoyeZongShu, dang, model.DangQianDengJiOf(zh)), nil
}

// ChaXunHaiBao 海报列表，带学员名与生成的文案
func ChaXunHaiBao(xueShengID int, mingCheng string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND h.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if mingCheng != "" {
		where += " AND h.ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	n, err := ChaXunYiXing("haibao h", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT h.id, h.xue_sheng_id, h.ming_cheng, h.sheng_cheng_shi_jian,"+
		" h.fen_xiang_status, x.ming_cheng FROM haibao h"+
		" LEFT JOIN xuesheng x ON x.id=h.xue_sheng_id WHERE " +
		where + " ORDER BY h.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	for _, r := range rows {
		xsID := toI(r["xue_sheng_id"])
		wb, e := HaiBaoWenAn(xsID)
		if e == nil {
			r["wen_an"] = wb.WenAn
		}
	}
	return rows, n, err
}

// DaoHaiBao 按 id 查海报
func DaoHaiBao(id int) (*model.HaiBao, error) {
	var (
		xsID  int
		ming  string
		scsj  string
		fxzt  string
	)
	err := DB.QueryRow(
		"SELECT xue_sheng_id, ming_cheng, sheng_cheng_shi_jian, fen_xiang_status"+
			" FROM haibao WHERE id=?", id).
		Scan(&xsID, &ming, &scsj, &fxzt)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.HaiBao{
		ID: id, XueShengID: xsID, MingCheng: ming,
		ShengChengShiJian: scsj, FenXiangStatus: fxzt,
	}, nil
}

// TianJiaHaiBao 新增海报
func TianJiaHaiBao(h model.HaiBao) (int, error) {
	if h.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if h.MingCheng == "" {
		return 0, fmt.Errorf("海报标题不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO haibao (xue_sheng_id, ming_cheng, sheng_cheng_shi_jian,"+
			" fen_xiang_status) VALUES (?,?,?,?)",
		h.XueShengID, h.MingCheng, h.ShengChengShiJian, h.FenXiangStatus)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiHaiBao 修改海报
func GaiGaiHaiBao(h model.HaiBao) error {
	if h.ID <= 0 {
		return fmt.Errorf("要改的海报不存在")
	}
	_, err := DB.Exec(
		"UPDATE haibao SET xue_sheng_id=?, ming_cheng=?, sheng_cheng_shi_jian=?,"+
			" fen_xiang_status=? WHERE id=?",
		h.XueShengID, h.MingCheng, h.ShengChengShiJian, h.FenXiangStatus, h.ID)
	return err
}

// ShanChuHaiBao 删海报
func ShanChuHaiBao(id int) error {
	if id <= 0 {
		return fmt.Errorf("海报编号不对")
	}
	_, err := DB.Exec("DELETE FROM haibao WHERE id=?", id)
	return err
}

// HaiBaoWenAn 生成海报时写的文案：连续打卡、课程数、时长
func HaiBaoWenAn(xueShengID int) (*model.HaiBaoShengCheng, error) {
	riQiList, err := QuanBuQiandaoRiQi(xueShengID)
	if err != nil {
		return nil, err
	}
	lianxu := 0
	if len(riQiList) > 0 {
		lianxu = model.LianXuTuiSuan(riQiList, riQiList[len(riQiList)-1])
	}
	var kechengShu int
	_ = DB.QueryRow("SELECT COUNT(*) FROM kecheng").Scan(&kechengShu)
	tj, err := TongJiShiChang(xueShengID)
	if err != nil {
		return nil, err
	}
	return &model.HaiBaoShengCheng{
		WenAn: fmt.Sprintf("%s 连续打卡%d天，学了%d门课，累计%.0f分钟",
			"我在三知三晓坚持学习", lianxu, kechengShu, tj.ZongShiChang),
		LianXuDaKa: lianxu, KechengShu: kechengShu,
		ZongShiChang: tj.ZongShiChang,
	}, nil
}

// ChaXunZhuLi 好友助力列表，带学员名
func ChaXunZhuLi(xueShengID int, zhuLiRen string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND z.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if zhuLiRen != "" {
		where += " AND z.zhu_li_ren LIKE ?"
		arg = append(arg, "%"+zhuLiRen+"%")
	}
	n, err := ChaXunYiXing("zhuli z", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT z.id, z.xue_sheng_id, z.zhu_li_ren, z.zhu_li_shi_jian,"+
		" z.zhu_li_ji_fen, x.ming_cheng FROM zhuli z"+
		" LEFT JOIN xuesheng x ON x.id=z.xue_sheng_id WHERE " +
		where + " ORDER BY z.id DESC"
	rows, e := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, e
}

// DaoZhuLi 按 id 查助力记录
func DaoZhuLi(id int) (*model.ZhuLi, error) {
	var (
		xsID   int
		zlr    string
		zlsj   string
		zljf   int
	)
	err := DB.QueryRow(
		"SELECT xue_sheng_id, zhu_li_ren, zhu_li_shi_jian, zhu_li_ji_fen"+
			" FROM zhuli WHERE id=?", id).
		Scan(&xsID, &zlr, &zlsj, &zljf)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.ZhuLi{
		ID: id, XueShengID: xsID, ZhuLiRen: zlr,
		ZhuLiShiJian: zlsj, ZhuLiJiFen: zljf,
	}, nil
}

// TianJiaZhuLi 新增助力记录，同时给学员加分
func TianJiaZhuLi(z model.ZhuLi) (int, error) {
	if z.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if z.ZhuLiRen == "" {
		return 0, fmt.Errorf("助力人不能为空")
	}
	if z.ZhuLiJiFen <= 0 {
		return 0, fmt.Errorf("助力积分要大于0")
	}
	if z.ZhuLiJiFen > 50 {
		return 0, fmt.Errorf("单次助力最多50积分")
	}
	tx, err := DB.Begin()
	if err != nil {
		return 0, err
	}
	defer tx.Rollback()
	if err := KaiHuJiFen(z.XueShengID); err != nil {
		return 0, err
	}
	res, err := tx.Exec(
		"INSERT INTO zhuli (xue_sheng_id, zhu_li_ren, zhu_li_shi_jian,"+
			" zhu_li_ji_fen) VALUES (?,?,?,?)",
		z.XueShengID, z.ZhuLiRen, z.ZhuLiShiJian, z.ZhuLiJiFen)
	if err != nil {
		return 0, err
	}
	// 助力积分进账户和流水
	if _, err = tx.Exec(
		"UPDATE jifen_account SET dang_qian=dang_qian+?,"+
			" lei_ji_huo_de=lei_ji_huo_de+? WHERE xue_sheng_id=?",
		z.ZhuLiJiFen, z.ZhuLiJiFen, z.XueShengID); err != nil {
		return 0, err
	}
	if _, err = tx.Exec(
		"INSERT INTO jifen_journal (xue_sheng_id, yi_dong, lei_xing,"+
			" bei_zhu, ri_qi) VALUES (?,?,?,?,?)",
		z.XueShengID, z.ZhuLiJiFen, "好友助力",
		z.ZhuLiRen+" 助力", model.RiQiXianTian()); err != nil {
		return 0, err
	}
	if err = tx.Commit(); err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiZhuLi 修改助力记录
func GaiGaiZhuLi(z model.ZhuLi) error {
	if z.ID <= 0 {
		return fmt.Errorf("要改的助力记录不存在")
	}
	_, err := DB.Exec(
		"UPDATE zhuli SET xue_sheng_id=?, zhu_li_ren=?, zhu_li_shi_jian=?,"+
			" zhu_li_ji_fen=? WHERE id=?",
		z.XueShengID, z.ZhuLiRen, z.ZhuLiShiJian, z.ZhuLiJiFen, z.ID)
	return err
}

// ShanChuZhuLi 删助力记录
func ShanChuZhuLi(id int) error {
	if id <= 0 {
		return fmt.Errorf("助力记录编号不对")
	}
	_, err := DB.Exec("DELETE FROM zhuli WHERE id=?", id)
	return err
}
