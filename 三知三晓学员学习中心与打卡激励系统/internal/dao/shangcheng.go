package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunShangCheng 商城商品列表
func ChaXunShangCheng(mingCheng, zhuangTai string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if mingCheng != "" {
		where += " AND ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	if zhuangTai != "" {
		where += " AND zhuang_tai=?"
		arg = append(arg, zhuangTai)
	}
	n, err := ChaXunYiXing("shangcheng", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT id, ming_cheng, xu_yao_ji_fen, ku_cun, zhuang_tai"+
		" FROM shangcheng WHERE " + where + " ORDER BY id DESC"
	rows, e := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, e
}

// DaoShangCheng 按 id 查商品
func DaoShangCheng(id int) (*model.ShangCheng, error) {
	var (
		ming string
		xyjf int
		kc   int
		zt   string
	)
	err := DB.QueryRow(
		"SELECT ming_cheng, xu_yao_ji_fen, ku_cun, zhuang_tai"+
			" FROM shangcheng WHERE id=?", id).
		Scan(&ming, &xyjf, &kc, &zt)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.ShangCheng{
		ID: id, MingCheng: ming, XuYaoJiFen: xyjf,
		KuCun: kc, ZhuangTai: zt,
	}, nil
}

// TianJiaShangCheng 新增商品
func TianJiaShangCheng(s model.ShangCheng) (int, error) {
	if s.MingCheng == "" {
		return 0, fmt.Errorf("商品名称不能为空")
	}
	if s.XuYaoJiFen <= 0 {
		return 0, fmt.Errorf("所需积分要大于0")
	}
	if s.KuCun < 0 {
		return 0, fmt.Errorf("库存不能是负数")
	}
	res, err := DB.Exec(
		"INSERT INTO shangcheng (ming_cheng, xu_yao_ji_fen, ku_cun, zhuang_tai)"+
			" VALUES (?,?,?,?)",
		s.MingCheng, s.XuYaoJiFen, s.KuCun, s.ZhuangTai)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiShangCheng 修改商品
func GaiGaiShangCheng(s model.ShangCheng) error {
	if s.ID <= 0 {
		return fmt.Errorf("要改的商品不存在")
	}
	_, err := DB.Exec(
		"UPDATE shangcheng SET ming_cheng=?, xu_yao_ji_fen=?, ku_cun=?,"+
			" zhuang_tai=? WHERE id=?",
		s.MingCheng, s.XuYaoJiFen, s.KuCun, s.ZhuangTai, s.ID)
	return err
}

// ShanChuShangCheng 删商品，兑换记录还挂着就拦住
func ShanChuShangCheng(id int) error {
	if id <= 0 {
		return fmt.Errorf("商品编号不对")
	}
	var n int
	if err := DB.QueryRow(
		"SELECT COUNT(*) FROM duihuan WHERE shang_pin_id=?", id).
		Scan(&n); err != nil {
		return err
	}
	if n > 0 {
		return fmt.Errorf("商品已经兑换出去%d次了，不能删", n)
	}
	_, err := DB.Exec("DELETE FROM shangcheng WHERE id=?", id)
	return err
}

// ChaXunDuiHuan 兑换记录列表，带商品名与学员名
func ChaXunDuiHuan(xueShengID, shangPinID int, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND d.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if shangPinID > 0 {
		where += " AND d.shang_pin_id=?"
		arg = append(arg, shangPinID)
	}
	n, err := ChaXunYiXing("duihuan d", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT d.id, d.xue_sheng_id, d.shang_pin_id, d.xiao_hao_ji_fen,"+
		" d.shi_jian, x.ming_cheng, s.ming_cheng FROM duihuan d"+
		" LEFT JOIN xuesheng x ON x.id=d.xue_sheng_id"+
		" LEFT JOIN shangcheng s ON s.id=d.shang_pin_id WHERE " +
		where + " ORDER BY d.id DESC"
	rows, e := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, e
}

// XiaoHaoDuiHuan 兑换：扣积分、减库存、写记录，一个事务里办完
func XiaoHaoDuiHuan(xueShengID, shangPinID int) (*model.DuiHuanJieSuan, error) {
	sp, err := DaoShangCheng(shangPinID)
	if err != nil {
		return nil, err
	}
	if sp == nil {
		return &model.DuiHuanJieSuan{
			OK: false, Msg: "商品不存在",
		}, nil
	}
	if sp.ZhuangTai != "上架" {
		return &model.DuiHuanJieSuan{
			OK: false, Msg: "商品下架了，兑不了",
		}, nil
	}
	if sp.KuCun <= 0 {
		return &model.DuiHuanJieSuan{
			OK: false, Msg: "商品没库存了",
		}, nil
	}
	if err := KaiHuJiFen(xueShengID); err != nil {
		return nil, err
	}
	acct, err := DaoJiFenAccount(xueShengID)
	if err != nil {
		return nil, err
	}
	if acct == nil {
		return &model.DuiHuanJieSuan{
			OK: false, Msg: "积分账户读不出来",
		}, nil
	}
	if acct.DangQian < sp.XuYaoJiFen {
		return &model.DuiHuanJieSuan{
			OK: false, Msg: "积分不够，还差" +
				fmt.Sprint(sp.XuYaoJiFen-acct.DangQian),
		}, nil
	}
	tx, err := DB.Begin()
	if err != nil {
		return nil, err
	}
	defer tx.Rollback()
	// 账户扣分
	if _, err = tx.Exec(
		"UPDATE jifen_account SET dang_qian=dang_qian-?,"+
			" lei_ji_xiao_fei=lei_ji_xiao_fei+? WHERE xue_sheng_id=?",
		sp.XuYaoJiFen, sp.XuYaoJiFen, xueShengID); err != nil {
		return nil, err
	}
	// 库存减一
	res, err := tx.Exec(
		"UPDATE shangcheng SET ku_cun=ku_cun-1 WHERE id=? AND ku_cun>0",
		shangPinID)
	if err != nil {
		return nil, err
	}
	if n, _ := res.RowsAffected(); n == 0 {
		return &model.DuiHuanJieSuan{
			OK: false, Msg: "库存刚被别人兑完了",
		}, nil
	}
	// 写兑换记录与流水
	if _, err = tx.Exec(
		"INSERT INTO duihuan (xue_sheng_id, shang_pin_id,"+
			" xiao_hao_ji_fen, shi_jian) VALUES (?,?,?,?)",
		xueShengID, shangPinID, sp.XuYaoJiFen, model.RiQiXianTian()); err != nil {
		return nil, err
	}
	if _, err = tx.Exec(
		"INSERT INTO jifen_journal (xue_sheng_id, yi_dong, lei_xing,"+
			" bei_zhu, ri_qi) VALUES (?,?,?,?,?)",
		xueShengID, -sp.XuYaoJiFen, "积分兑换",
		"兑换"+sp.MingCheng, model.RiQiXianTian()); err != nil {
		return nil, err
	}
	if err = tx.Commit(); err != nil {
		return nil, err
	}
	return &model.DuiHuanJieSuan{
		OK: true, XueShengID: xueShengID,
		ShangPinMing: sp.MingCheng, XiaoHao: sp.XuYaoJiFen,
		KuCun: sp.KuCun - 1, DangQian: acct.DangQian - sp.XuYaoJiFen,
	}, nil
}
