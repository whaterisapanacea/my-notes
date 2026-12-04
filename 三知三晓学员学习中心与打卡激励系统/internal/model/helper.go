package model

import "time"

// nowDate 今天的日期串，格式 2006-01-02
func nowDate() string {
	return time.Now().Format("2006-01-02")
}

// addDays 日期加减天数，days 可为负
func addDays(date string, days int) string {
	t, err := time.Parse("2006-01-02", date)
	if err != nil {
		return date
	}
	return t.AddDate(0, 0, days).Format("2006-01-02")
}

// RiQiXianTian 今天的日期串
func RiQiXianTian() string {
	return nowDate()
}

// RiQiHouTian 后天
func RiQiHouTian() string {
	return addDays(nowDate(), 1)
}

// RiQiZuoHou 昨天
func RiQiZuoHou() string {
	return addDays(nowDate(), -1)
}
