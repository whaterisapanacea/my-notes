package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunQiandao 签到列表，带学员名
func ChaXunQiandao(xueShengID int, riQiKaiShi, riQiJieShu string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND q.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if riQiKaiShi != "" {
		where += " AND q.ri_qi>=?"
		arg = append(arg, riQiKaiShi)
	}
	if riQiJieShu != "" {
		where += " AND q.ri_qi<=?"
		arg = append(arg, riQiJieShu)
	}
	n, err := ChaXunYiXing("qiandao q", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT q.id, q.xue_sheng_id, q.ri_qi, q.lianxu_da_ka,"+
		" q.zhuang_tai, x.ming_cheng FROM qiandao q"+
		" LEFT JOIN xuesheng x ON x.id=q.xue_sheng_id WHERE " +
		where + " ORDER BY q.ri_qi DESC, q.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// DaoQiandao 按 id 查签到记录
func DaoQiandao(id int) (*model.Qiandao, error) {
	var (
		xsID  int
		riQi  string
		lianxu int
		zt    string
	)
	err := DB.QueryRow(
		"SELECT xue_sheng_id, ri_qi, lianxu_da_ka, zhuang_tai"+
			" FROM qiandao WHERE id=?", id).
		Scan(&xsID, &riQi, &lianxu, &zt)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.Qiandao{
		ID: id, XueShengID: xsID, RiQi: riQi,
		LianXuDaKa: lianxu, ZhuangTai: zt,
	}, nil
}

// YiCunZaiQiandao 学员某天是不是已经签过了
func YiCunZaiQiandao(xueShengID int, riQi string) (bool, error) {
	var n int
	err := DB.QueryRow(
		"SELECT COUNT(*) FROM qiandao WHERE xue_sheng_id=? AND ri_qi=?",
		xueShengID, riQi).Scan(&n)
	return n > 0, err
}

// QuanBuQiandaoRiQi 学员的全部签到日期，升序，结算连续天数用
func QuanBuQiandaoRiQi(xueShengID int) ([]string, error) {
	rows, err := QuanBuChaXun(
		"SELECT ri_qi FROM qiandao WHERE xue_sheng_id=?"+
			" ORDER BY ri_qi", []any{xueShengID})
	if err != nil {
		return nil, err
	}
	out := make([]string, 0, len(rows))
	for _, r := range rows {
		out = append(out, toS(r["ri_qi"]))
	}
	return out, nil
}

// TianJiaQiandao 写一条签到记录
func TianJiaQiandao(q model.Qiandao) (int, error) {
	res, err := DB.Exec(
		"INSERT INTO qiandao (xue_sheng_id, ri_qi, lianxu_da_ka, zhuang_tai)"+
			" VALUES (?,?,?,?)",
		q.XueShengID, q.RiQi, q.LianXuDaKa, q.ZhuangTai)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// ShanChuQiandao 删签到记录，只允许删还没结算当天的
func ShanChuQiandao(id int) error {
	if id <= 0 {
		return fmt.Errorf("签到记录编号不对")
	}
	q, err := DaoQiandao(id)
	if err != nil {
		return err
	}
	if q == nil {
		return fmt.Errorf("签到记录不存在")
	}
	if q.RiQi == model.RiQiXianTian() {
		return fmt.Errorf("今天的记录已经参与结算了，不能删")
	}
	_, err = DB.Exec("DELETE FROM qiandao WHERE id=?", id)
	return err
}

// ChaXunBuQian 补签卡列表，带学员名
func ChaXunBuQian(xueShengID int, kaHao string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND b.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if kaHao != "" {
		where += " AND b.ka_hao LIKE ?"
		arg = append(arg, "%"+kaHao+"%")
	}
	n, err := ChaXunYiXing("buqian b", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT b.id, b.xue_sheng_id, b.ka_hao, b.shu_liang,"+
		" b.zhuang_tai, x.ming_cheng FROM buqian b"+
		" LEFT JOIN xuesheng x ON x.id=b.xue_sheng_id WHERE " +
		where + " ORDER BY b.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// DaoBuQian 按 id 查补签卡
func DaoBuQian(id int) (*model.BuQian, error) {
	var (
		xsID  int
		kaHao string
		sl    int
		zt    string
	)
	err := DB.QueryRow(
		"SELECT xue_sheng_id, ka_hao, shu_liang, zhuang_tai"+
			" FROM buqian WHERE id=?", id).
		Scan(&xsID, &kaHao, &sl, &zt)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.BuQian{
		ID: id, XueShengID: xsID, KaHao: kaHao,
		ShuLiang: sl, ZhuangTai: zt,
	}, nil
}

// TianJiaBuQian 新增补签卡
func TianJiaBuQian(b model.BuQian) (int, error) {
	if b.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if b.KaHao == "" {
		return 0, fmt.Errorf("卡号不能为空")
	}
	if b.ShuLiang <= 0 {
		return 0, fmt.Errorf("数量要大于0")
	}
	res, err := DB.Exec(
		"INSERT INTO buqian (xue_sheng_id, ka_hao, shu_liang, zhuang_tai)"+
			" VALUES (?,?,?,?)",
		b.XueShengID, b.KaHao, b.ShuLiang, b.ZhuangTai)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiBuQian 修改补签卡
func GaiGaiBuQian(b model.BuQian) error {
	if b.ID <= 0 {
		return fmt.Errorf("要改的补签卡不存在")
	}
	_, err := DB.Exec(
		"UPDATE buqian SET xue_sheng_id=?, ka_hao=?, shu_liang=?,"+
			" zhuang_tai=? WHERE id=?",
		b.XueShengID, b.KaHao, b.ShuLiang, b.ZhuangTai, b.ID)
	return err
}

// ShanChuBuQian 删补签卡
func ShanChuBuQian(id int) error {
	if id <= 0 {
		return fmt.Errorf("补签卡编号不对")
	}
	_, err := DB.Exec("DELETE FROM buqian WHERE id=?", id)
	return err
}

// ShiYongBuQianCard 用一张卡：卡数量减一
func ShiYongBuQianCard(id int) error {
	if id <= 0 {
		return fmt.Errorf("补签卡编号不对")
	}
	res, err := DB.Exec(
		"UPDATE buqian SET shu_liang=shu_liang-1 WHERE id=? AND shu_liang>0",
		id)
	if err != nil {
		return err
	}
	n, _ := res.RowsAffected()
	if n == 0 {
		return fmt.Errorf("这张卡已经用完了")
	}
	return nil
}

// ChaXunJiangLi 签到奖励列表，带学员名
func ChaXunJiangLi(xueShengID int, leiXing string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND j.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	if leiXing != "" {
		where += " AND j.lei_xing=?"
		arg = append(arg, leiXing)
	}
	n, err := ChaXunYiXing("jiangli j", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT j.id, j.xue_sheng_id, j.lei_xing, j.jiang_fen,"+
		" j.fa_fang_ri_qi, x.ming_cheng FROM jiangli j"+
		" LEFT JOIN xuesheng x ON x.id=j.xue_sheng_id WHERE " +
		where + " ORDER BY j.id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// TianJiaJiangLi 新增签到奖励
func TianJiaJiangLi(j model.JiangLi) (int, error) {
	if j.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if j.LeiXing == "" {
		return 0, fmt.Errorf("奖励类型不能为空")
	}
	if j.JiangFen <= 0 {
		return 0, fmt.Errorf("奖励积分要大于0")
	}
	res, err := DB.Exec(
		"INSERT INTO jiangli (xue_sheng_id, lei_xing, jiang_fen, fa_fang_ri_qi)"+
			" VALUES (?,?,?,?)",
		j.XueShengID, j.LeiXing, j.JiangFen, j.FaFangRiQi)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiJiangLi 修改签到奖励
func GaiGaiJiangLi(j model.JiangLi) error {
	if j.ID <= 0 {
		return fmt.Errorf("要改的奖励不存在")
	}
	_, err := DB.Exec(
		"UPDATE jiangli SET xue_sheng_id=?, lei_xing=?, jiang_fen=?,"+
			" fa_fang_ri_qi=? WHERE id=?",
		j.XueShengID, j.LeiXing, j.JiangFen, j.FaFangRiQi, j.ID)
	return err
}

// ShanChuJiangLi 删签到奖励
func ShanChuJiangLi(id int) error {
	if id <= 0 {
		return fmt.Errorf("奖励编号不对")
	}
	_, err := DB.Exec("DELETE FROM jiangli WHERE id=?", id)
	return err
}
