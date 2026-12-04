package dao

// YiFaJiang 学员是不是已经领过这条里程碑奖励
func YiFaJiang(xueShengID int, leiXing string) bool {
	var n int
	err := DB.QueryRow(
		"SELECT COUNT(*) FROM jiangli WHERE xue_sheng_id=? AND lei_xing=?",
		xueShengID, leiXing).Scan(&n)
	return err == nil && n > 0
}
