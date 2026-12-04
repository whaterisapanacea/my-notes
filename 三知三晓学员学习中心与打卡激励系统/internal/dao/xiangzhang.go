package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunXiangZhang 勋章列表
func ChaXunXiangZhang(mingCheng string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if mingCheng != "" {
		where += " AND ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	n, err := ChaXunYiXing("xiangzhang", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT id, ming_cheng, tu_biao, tiao_jian, fa_fang_ren_shu"+
		" FROM xiangzhang WHERE " + where + " ORDER BY id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// DaoXiangZhang 按 id 查勋章
func DaoXiangZhang(id int) (*model.XiangZhang, error) {
	var (
		ming  string
		tb    string
		tj    string
		frs   int
	)
	err := DB.QueryRow(
		"SELECT ming_cheng, tu_biao, tiao_jian, fa_fang_ren_shu"+
			" FROM xiangzhang WHERE id=?", id).
		Scan(&ming, &tb, &tj, &frs)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.XiangZhang{
		ID: id, MingCheng: ming, TuBiao: tb,
		TiaoJian: tj, FaFangRenShu: frs,
	}, nil
}

// TianJiaXiangZhang 新增勋章
func TianJiaXiangZhang(x model.XiangZhang) (int, error) {
	if x.MingCheng == "" {
		return 0, fmt.Errorf("勋章名称不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO xiangzhang (ming_cheng, tu_biao, tiao_jian, fa_fang_ren_shu)"+
			" VALUES (?,?,?,?)",
		x.MingCheng, x.TuBiao, x.TiaoJian, x.FaFangRenShu)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiXiangZhang 修改勋章
func GaiGaiXiangZhang(x model.XiangZhang) error {
	if x.ID <= 0 {
		return fmt.Errorf("要改的勋章不存在")
	}
	_, err := DB.Exec(
		"UPDATE xiangzhang SET ming_cheng=?, tu_biao=?, tiao_jian=?,"+
			" fa_fang_ren_shu=? WHERE id=?",
		x.MingCheng, x.TuBiao, x.TiaoJian, x.FaFangRenShu, x.ID)
	return err
}

// ShanChuXiangZhang 删勋章，获得记录还挂着就拦住
func ShanChuXiangZhang(id int) error {
	if id <= 0 {
		return fmt.Errorf("勋章编号不对")
	}
	var n int
	if err := DB.QueryRow(
		"SELECT COUNT(*) FROM xiangzhang_honor WHERE xiangzhang_id=?", id).
		Scan(&n); err != nil {
		return err
	}
	if n > 0 {
		return fmt.Errorf("勋章已经发出去%d枚了，不能删", n)
	}
	_, err := DB.Exec("DELETE FROM xiangzhang WHERE id=?", id)
	return err
}

// YiHuoDeZheMeiXiangZhang 学员是不是已经拿过这枚勋章了
func YiHuoDeZheMeiXiangZhang(xueShengID, xiangzhangID int) (bool, error) {
	var n int
	err := DB.QueryRow(
		"SELECT COUNT(*) FROM xiangzhang_honor WHERE xue_sheng_id=?"+
			" AND xiangzhang_id=?", xueShengID, xiangzhangID).Scan(&n)
	return n > 0, err
}

// TianJiaXiangZhangHonor 写勋章获得记录，人数加一
func TianJiaXiangZhangHonor(xueShengID, xiangzhangID int, riQi string) (int, error) {
	tx, err := DB.Begin()
	if err != nil {
		return 0, err
	}
	defer tx.Rollback()
	res, err := tx.Exec(
		"INSERT INTO xiangzhang_honor (xue_sheng_id, xiangzhang_id, ri_qi)"+
			" VALUES (?,?,?)",
		xueShengID, xiangzhangID, riQi)
	if err != nil {
		return 0, err
	}
	if _, err = tx.Exec(
		"UPDATE xiangzhang SET fa_fang_ren_shu=fa_fang_ren_shu+1 WHERE id=?",
		xiangzhangID); err != nil {
		return 0, err
	}
	if err = tx.Commit(); err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// ChaXunXiangZhangHonor 获得记录列表，带勋章名与学员名
func ChaXunXiangZhangHonor(xueShengID, xiangzhangID int, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND h.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if xiangzhangID > 0 {
		where += " AND h.xiangzhang_id=?"
		arg = append(arg, xiangzhangID)
	}
	n, err := ChaXunYiXing("xiangzhang_honor h", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT h.id, h.xue_sheng_id, h.xiangzhang_id, h.ri_qi,"+
		" x.ming_cheng, z.ming_cheng FROM xiangzhang_honor h"+
		" LEFT JOIN xuesheng x ON x.id=h.xue_sheng_id"+
		" LEFT JOIN xiangzhang z ON z.id=h.xiangzhang_id WHERE " +
		where + " ORDER BY h.id DESC"
	rows, e := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, e
}

// ShanChuXiangZhangHonor 删获得记录，同时把勋章人数减回去
func ShanChuXiangZhangHonor(id int) error {
	if id <= 0 {
		return fmt.Errorf("获得记录编号不对")
	}
	var xzID int
	if err := DB.QueryRow(
		"SELECT xiangzhang_id FROM xiangzhang_honor WHERE id=?", id).
		Scan(&xzID); err != nil {
		return err
	}
	tx, err := DB.Begin()
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if _, err = tx.Exec(
		"DELETE FROM xiangzhang_honor WHERE id=?", id); err != nil {
		return err
	}
	if _, err = tx.Exec(
		"UPDATE xiangzhang SET fa_fang_ren_shu=fa_fang_ren_shu-1 WHERE id=?",
		xzID); err != nil {
		return err
	}
	return tx.Commit()
}
