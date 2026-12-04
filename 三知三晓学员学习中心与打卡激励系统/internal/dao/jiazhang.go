package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunJiaZhang 家长旁看列表，带学员名
func ChaXunJiaZhang(xueShengID int, mingCheng string, ye, daXiao int) ([]map[string]any, int, error) {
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
	n, err := ChaXunYiXing("jiazhang j", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT j.id, j.xue_sheng_id, j.ming_cheng, j.quan_xian,"+
		" j.sheng_xiao_ri_qi, x.ming_cheng AS xue_ming FROM jiazhang j"+
		" LEFT JOIN xuesheng x ON x.id=j.xue_sheng_id WHERE " +
		where + " ORDER BY j.id DESC"
	rows, e := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, e
}

// DaoJiaZhang 按 id 查旁看关系
func DaoJiaZhang(id int) (*model.BaiFangZhuanJia, error) {
	var (
		xsID  int
		ming  string
		qx    string
		sxrq  string
	)
	err := DB.QueryRow(
		"SELECT xue_sheng_id, ming_cheng, quan_xian, sheng_xiao_ri_qi"+
			" FROM jiazhang WHERE id=?", id).
		Scan(&xsID, &ming, &qx, &sxrq)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.BaiFangZhuanJia{
		ID: id, XueShengID: xsID, MingCheng: ming,
		QianXian: qx, ShengXiao: sxrq,
	}, nil
}

// TianJiaJiaZhang 新增旁看关系
func TianJiaJiaZhang(j model.BaiFangZhuanJia) (int, error) {
	if j.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if j.MingCheng == "" {
		return 0, fmt.Errorf("家长称呼不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO jiazhang (xue_sheng_id, ming_cheng, quan_xian,"+
			" sheng_xiao_ri_qi) VALUES (?,?,?,?)",
		j.XueShengID, j.MingCheng, j.QianXian, j.ShengXiao)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiJiaZhang 修改旁看关系
func GaiGaiJiaZhang(j model.BaiFangZhuanJia) error {
	if j.ID <= 0 {
		return fmt.Errorf("要改的旁看关系不存在")
	}
	_, err := DB.Exec(
		"UPDATE jiazhang SET xue_sheng_id=?, ming_cheng=?, quan_xian=?,"+
			" sheng_xiao_ri_qi=? WHERE id=?",
		j.XueShengID, j.MingCheng, j.QianXian, j.ShengXiao, j.ID)
	return err
}

// ShanChuJiaZhang 删旁看关系，留言还挂着就拦住
func ShanChuJiaZhang(id int) error {
	if id <= 0 {
		return fmt.Errorf("旁看关系编号不对")
	}
	var n int
	if err := DB.QueryRow(
		"SELECT COUNT(*) FROM bai_fang_ping_lun WHERE bai_fang_id=?", id).
		Scan(&n); err != nil {
		return err
	}
	if n > 0 {
		return fmt.Errorf("还有%d条留言挂着，先删留言", n)
	}
	_, err := DB.Exec("DELETE FROM jiazhang WHERE id=?", id)
	return err
}

// ChaXunBaiFangPingLun 旁看留言列表
func ChaXunBaiFangPingLun(xueShengID int, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if xueShengID > 0 {
		where += " AND p.xue_sheng_id=?"
		arg = append(arg, xueShengID)
	}
	n, err := ChaXunYiXing("bai_fang_ping_lun p", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT p.id, p.xue_sheng_id, p.bai_fang_id, p.nei_rong,"+
		" p.ping_lun_ren, p.ri_qi FROM bai_fang_ping_lun p WHERE " +
		where + " ORDER BY p.id DESC"
	rows, e := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, e
}

// TianJiaBaiFangPingLun 新增留言
func TianJiaBaiFangPingLun(p model.BaiFangPingLun) (int, error) {
	if p.XueShengID <= 0 {
		return 0, fmt.Errorf("先选一个学员")
	}
	if p.BaiFangID <= 0 {
		return 0, fmt.Errorf("旁看关系不存在")
	}
	if p.NeiRong == "" {
		return 0, fmt.Errorf("留言内容不能为空")
	}
	res, err := DB.Exec(
		"INSERT INTO bai_fang_ping_lun (xue_sheng_id, bai_fang_id,"+
			" nei_rong, ping_lun_ren, ri_qi) VALUES (?,?,?,?,?)",
		p.XueShengID, p.BaiFangID, p.NeiRong,
		p.PingLunRen, p.RiQi)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	return int(id), nil
}

// GaiGaiBaiFangPingLun 修改留言
func GaiGaiBaiFangPingLun(p model.BaiFangPingLun) error {
	if p.ID <= 0 {
		return fmt.Errorf("要改的留言不存在")
	}
	_, err := DB.Exec(
		"UPDATE bai_fang_ping_lun SET nei_rong=?, ping_lun_ren=? WHERE id=?",
		p.NeiRong, p.PingLunRen, p.ID)
	return err
}

// ShanChuBaiFangPingLun 删留言
func ShanChuBaiFangPingLun(id int) error {
	if id <= 0 {
		return fmt.Errorf("留言编号不对")
	}
	_, err := DB.Exec("DELETE FROM bai_fang_ping_lun WHERE id=?", id)
	return err
}

// BaiFangXiangQingDao 旁看详情页数据
func BaiFangXiangQingDao(xueShengID int) (*model.BaiFangXiangQing, error) {
	xs, err := DaoXueSheng(xueShengID)
	if err != nil {
		return nil, err
	}
	if xs == nil {
		return nil, fmt.Errorf("学员不存在")
	}
	jz, err := DaoJiaZhangByXueSheng(xueShengID)
	if err != nil {
		return nil, err
	}
	// 课程数
	var kechengShu int
	_ = DB.QueryRow("SELECT COUNT(*) FROM kecheng").Scan(&kechengShu)
	// 连续打卡
	riQiList, err := QuanBuQiandaoRiQi(xueShengID)
	if err != nil {
		return nil, err
	}
	lianxu := 0
	if len(riQiList) > 0 {
		lianxu = model.LianXuTuiSuan(riQiList, riQiList[len(riQiList)-1])
	}
	// 积分与成长值
	acct, err := DaoJiFenAccount(xueShengID)
	if err != nil {
		return nil, err
	}
	dang := 0
	if acct != nil {
		dang = acct.DangQian
	}
	zh, err := DaoChengZhang(xueShengID)
	if err != nil {
		return nil, err
	}
	// 报告数
	var baogaoShu int
	_ = DB.QueryRow(
		"SELECT COUNT(*) FROM baogao WHERE xue_sheng_id=?", xueShengID).
		Scan(&baogaoShu)
	return &model.BaiFangXiangQing{
		XueSheng:       *xs,
		BaiFang:        *jz,
		KechengShu:     kechengShu,
		QiandaoLianXu:  lianxu,
		DangQianJiFen:  dang,
		ChengZhangZhi:  zh,
		DangQianDengJi: model.DangQianDengJiOf(zh),
		BaogaoShu:      baogaoShu,
	}, nil
}

// DaoJiaZhangByXueSheng 查学员的旁看关系
func DaoJiaZhangByXueSheng(xueShengID int) (*model.BaiFangZhuanJia, error) {
	var (
		ming string
		qx    string
		sxrq  string
	)
	err := DB.QueryRow(
		"SELECT ming_cheng, quan_xian, sheng_xiao_ri_qi"+
			" FROM jiazhang WHERE xue_sheng_id=? ORDER BY id LIMIT 1",
		xueShengID).Scan(&ming, &qx, &sxrq)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.BaiFangZhuanJia{
		XueShengID: xueShengID, MingCheng: ming,
		QianXian: qx, ShengXiao: sxrq,
	}, nil
}
