package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunJiFen 积分账户列表，带学员名与等级
func ChaXunJiFen(mingCheng string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if mingCheng != "" {
		where += " AND x.ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	n, err := ChaXunYiXing(
		"jifen_account a LEFT JOIN xuesheng x ON x.id=a.xue_sheng_id", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT a.xue_sheng_id, a.dang_qian, a.lei_ji_huo_de,"+
		" a.lei_ji_xiao_fei, x.ming_cheng FROM jifen_account a"+
		" LEFT JOIN xuesheng x ON x.id=a.xue_sheng_id WHERE " +
		where + " ORDER BY a.dang_qian DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	for _, r := range rows {
		zh := float64(toI(r["dang_qian"]))
		r["deng_ji"] = model.DangQianDengJiOf(zh)
	}
	return rows, n, err
}

// DaoJiFenAccount 查单个学员的账户，没有就返回空
func DaoJiFenAccount(xueShengID int) (*model.JiFenAccount, error) {
	var (
		dang, huo, xiao int
	)
	err := DB.QueryRow(
		"SELECT dang_qian, lei_ji_huo_de, lei_ji_xiao_fei"+
			" FROM jifen_account WHERE xue_sheng_id=?", xueShengID).
		Scan(&dang, &huo, &xiao)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.JiFenAccount{
		XueShengID: xueShengID, DangQian: dang,
		LeiJiHuoDe: huo, LeiJiXiaoFei: xiao,
	}, nil
}

// KaiHuJiFen 开户：账户不存在就先建一个
func KaiHuJiFen(xueShengID int) error {
	_, err := DB.Exec(
		"INSERT OR IGNORE INTO jifen_account (xue_sheng_id) VALUES (?)", xueShengID)
	return err
}

// JieKuanJiFen 加扣积分，账户不够扣就拦住
func JieKuanJiFen(xueShengID int, yiDong int) (*model.JiFenJieKuan, error) {
	if err := KaiHuJiFen(xueShengID); err != nil {
		return nil, err
	}
	acct, err := DaoJiFenAccount(xueShengID)
	if err != nil {
		return nil, err
	}
	if acct == nil {
		return nil, fmt.Errorf("账户读不出来")
	}
	dang := acct.DangQian + yiDong
	if dang < 0 {
		return &model.JiFenJieKuan{
			OK: false, Msg: "积分不够，扣不了",
		}, nil
	}
	_, err = DB.Exec(
		"UPDATE jifen_account SET dang_qian=? WHERE xue_sheng_id=?", dang, xueShengID)
	if err != nil {
		return nil, err
	}
	if yiDong > 0 {
		_, _ = DB.Exec(
			"UPDATE jifen_account SET lei_ji_huo_de=lei_ji_huo_de+? WHERE xue_sheng_id=?",
			yiDong, xueShengID)
	} else {
		_, _ = DB.Exec(
			"UPDATE jifen_account SET lei_ji_xiao_fei=lei_ji_xiao_fei+? WHERE xue_sheng_id=?",
			-yiDong, xueShengID)
	}
	return &model.JiFenJieKuan{
		OK: true, XueShengID: xueShengID,
		YiDong: yiDong, DangQian: dang,
	}, nil
}

// TianJiaJiFenJournal 写一条积分流水
func TianJiaJiFenJournal(j model.JiFenJournal) (int, error) {
	res, err := DB.Exec(
		"INSERT INTO jifen_journal (xue_sheng_id, yi_dong, lei_xing,"+
			" bei_zhu, ri_qi) VALUES (?,?,?,?,?)",
		j.XueShengID, j.YiDong, j.LeiXing, j.BeiZhu, j.RiQi)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// ChaXunJiFenJournal 积分流水列表，按日期倒序
func ChaXunJiFenJournal(xueShengID int, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND j.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	n, err := ChaXunYiXing("jifen_journal j", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT j.id, j.xue_sheng_id, j.yi_dong, j.lei_xing,"+
		" j.bei_zhu, j.ri_qi, x.ming_cheng FROM jifen_journal j"+
		" LEFT JOIN xuesheng x ON x.id=j.xue_sheng_id WHERE " +
		where + " ORDER BY j.ri_qi DESC, j.id DESC"
	rows, e := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, e
}

// ChaXunChengZhang 成长值列表，带学员名、等级与升级进度
func ChaXunChengZhang(mingCheng string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if mingCheng != "" {
		where += " AND x.ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	n, err := ChaXunYiXing(
		"chengzhang c LEFT JOIN xuesheng x ON x.id=c.xue_sheng_id", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT c.xue_sheng_id, c.zhi, x.ming_cheng FROM chengzhang c"+
		" LEFT JOIN xuesheng x ON x.id=c.xue_sheng_id WHERE " +
		where + " ORDER BY c.zhi DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	for _, r := range rows {
		zh := toF(r["zhi"])
		r["deng_ji"] = model.DangQianDengJiOf(zh)
		r["jin_du"] = model.JinDuOf(zh)
		tj := model.ShengJiTiaoJian{
			DangQianDengJi: model.DangQianDengJiOf(zh),
			XiaYiDengJi:    model.XiaYiDengJiOf(zh),
			YaoHao:         model.YaoHaoOf(zh),
			YiYou:          zh,
		}
		_ = tj
	}
	return rows, n, err
}

// DaoChengZhang 查单个学员成长值，没有返回 0
func DaoChengZhang(xueShengID int) (float64, error) {
	var zhi float64
	err := DB.QueryRow(
		"SELECT zhi FROM chengzhang WHERE xue_sheng_id=?", xueShengID).
		Scan(&zhi)
	if err == sql.ErrNoRows {
		return 0, nil
	}
	return zhi, err
}

// TianJiaChengZhang 成长值累加
func TianJiaChengZhang(xueShengID int, zengJia float64) error {
	if err := KaiHuJiFen(xueShengID); err != nil {
		return err
	}
	_, err := DB.Exec(
		"INSERT OR IGNORE INTO chengzhang (xue_sheng_id) VALUES (?)", xueShengID)
	if err != nil {
		return err
	}
	_, err = DB.Exec(
		"UPDATE chengzhang SET zhi=zhi+? WHERE xue_sheng_id=?", zengJia, xueShengID)
	return err
}
