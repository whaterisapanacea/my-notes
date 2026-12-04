package dao

import (
	"database/sql"
	"fmt"
	"sanxiao/internal/model"
)

// ChaXunXueShengQingKuang 老师端：学员学习情况一览
// 按学员聚合签到天数、连续打卡、累计学习时长、当前积分与等级
func ChaXunXueShengQingKuang(mingCheng string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if mingCheng != "" {
		where += " AND x.ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	n, err := ChaXunYiXing(
		"xuesheng x LEFT JOIN jifen_account a ON a.xue_sheng_id=x.id", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := `
SELECT x.id, x.ming_cheng, x.ban_ji,
  (SELECT COUNT(*) FROM qiandao q WHERE q.xue_sheng_id=x.id) AS qiandao_tian_shu,
  (SELECT IFNULL(SUM(s.shi_chang),0) FROM shichang s
     WHERE s.xue_sheng_id=x.id) AS zong_shi_chang,
  IFNULL(a.dang_qian,0) AS dang_qian,
  IFNULL(c.zhi,0) AS zhi
FROM xuesheng x
LEFT JOIN jifen_account a ON a.xue_sheng_id=x.id
LEFT JOIN chengzhang c ON c.xue_sheng_id=x.id
WHERE ` + where + ` ORDER BY x.id DESC`
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	for _, r := range rows {
		// 连续打卡：从签到日期里推算
		riQiList, e := QuanBuQiandaoRiQi(toI(r["id"]))
		if e == nil && len(riQiList) > 0 {
			r["lian_xu_da_ka"] = model.LianXuTuiSuan(riQiList,
				riQiList[len(riQiList)-1])
		} else {
			r["lian_xu_da_ka"] = 0
		}
		zh := toF(r["zhi"])
		r["deng_ji"] = model.DangQianDengJiOf(zh)
	}
	return rows, n, err
}

// ChaXunXueSheng 学员列表，带查询条件
func ChaXunXueSheng(mingCheng string, ye, daXiao int) ([]map[string]any, int, error) {
	where := "1=1"
	arg := []any{}
	if mingCheng != "" {
		where += " AND ming_cheng LIKE ?"
		arg = append(arg, "%"+mingCheng+"%")
	}
	n, err := ChaXunYiXing("xuesheng", where, arg)
	if err != nil {
		return nil, 0, err
	}
	sqlStr := "SELECT id, ming_cheng, ban_ji, xue_nian FROM xuesheng WHERE " +
		where + " ORDER BY id DESC"
	rows, err := FenYeChaXun(sqlStr, arg, ye, daXiao)
	return rows, n, err
}

// QuanBuXueSheng 全部学员，下拉框用
func QuanBuXueSheng() ([]model.XueSheng, error) {
	rows, err := QuanBuChaXun(
		"SELECT id, ming_cheng, ban_ji, xue_nian FROM xuesheng ORDER BY id", nil)
	if err != nil {
		return nil, err
	}
	out := make([]model.XueSheng, 0, len(rows))
	for _, r := range rows {
		out = append(out, model.XueSheng{
			ID:        toI(r["id"]),
			MingCheng: toS(r["ming_cheng"]),
			BanJi:     toS(r["ban_ji"]),
			XueNian:   toS(r["xue_nian"]),
		})
	}
	return out, nil
}

// DaoXueSheng 按 id 查单个学员
func DaoXueSheng(id int) (*model.XueSheng, error) {
	var (
		ming string
		ban  string
		nian string
	)
	err := DB.QueryRow(
		"SELECT ming_cheng, ban_ji, xue_nian FROM xuesheng WHERE id=?",
		id).Scan(&ming, &ban, &nian)
	if err == sql.ErrNoRows {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &model.XueSheng{ID: id, MingCheng: ming, BanJi: ban, XueNian: nian}, nil
}

// TianJiaXueSheng 新增学员，重名返回老 id
func TianJiaXueSheng(x model.XueSheng) (int, error) {
	if x.MingCheng == "" {
		return 0, fmt.Errorf("学员姓名不能为空")
	}
	var lao int
	err := DB.QueryRow(
		"SELECT id FROM xuesheng WHERE ming_cheng=?", x.MingCheng).Scan(&lao)
	if err == nil {
		return lao, nil
	}
	if err != sql.ErrNoRows {
		return 0, err
	}
	res, err := DB.Exec(
		"INSERT INTO xuesheng (ming_cheng, ban_ji, xue_nian) VALUES (?,?,?)",
		x.MingCheng, x.BanJi, x.XueNian)
	if err != nil {
		return 0, err
	}
	id, _ := res.LastInsertId()
	// 新学员顺手把积分账户和成长值开户
	_, _ = DB.Exec(
		"INSERT OR IGNORE INTO jifen_account (xue_sheng_id) VALUES (?)", id)
	_, _ = DB.Exec(
		"INSERT OR IGNORE INTO chengzhang (xue_sheng_id) VALUES (?)", id)
	return int(id), nil
}

// GaiGaiXueSheng 修改学员
func GaiGaiXueSheng(x model.XueSheng) error {
	if x.ID <= 0 {
		return fmt.Errorf("要改的学员不存在")
	}
	_, err := DB.Exec(
		"UPDATE xuesheng SET ming_cheng=?, ban_ji=?, xue_nian=? WHERE id=?",
		x.MingCheng, x.BanJi, x.XueNian, x.ID)
	return err
}

// ShanChuXueSheng 删除学员，关联数据还挂着就拦住
func ShanChuXueSheng(id int) error {
	if id <= 0 {
		return fmt.Errorf("学员编号不对")
	}
	// 按学员维度挂着的表，删之前都查一遍
	guanlianBiao := []string{
		"jihua", "shichang", "mubiao", "qiandao", "buqian",
		"jiangli", "duihuan", "jiazhang", "baogao", "haibao",
		"zhuli", "xiangzhang_honor",
	}
	for _, biao := range guanlianBiao {
		var n int
		if err := DB.QueryRow(
			"SELECT COUNT(*) FROM "+biao+" WHERE xue_sheng_id=?", id).
			Scan(&n); err != nil {
			return err
		}
		if n > 0 {
			return fmt.Errorf(
				"学员还有%s数据挂着，先把那些清了再来删", biao)
		}
	}
	_, err := DB.Exec("DELETE FROM xuesheng WHERE id=?", id)
	if err != nil {
		return err
	}
	// 账户类小表跟着清干净
	for _, biao := range []string{"jifen_account", "chengzhang"} {
		_, _ = DB.Exec("DELETE FROM "+biao+" WHERE xue_sheng_id=?", id)
	}
	return nil
}
