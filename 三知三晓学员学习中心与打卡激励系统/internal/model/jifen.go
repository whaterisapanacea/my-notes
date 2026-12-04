package model

// JiFenAccount 积分账户
type JiFenAccount struct {
	XueShengID   int `json:"xueShengId"`
	DangQian     int `json:"dangQian"`
	LeiJiHuoDe   int `json:"leiJiHuoDe"`
	LeiJiXiaoFei int `json:"leiJiXiaoFei"`
}

// JiFenRow 积分账户列表一行，带学员名
type JiFenRow struct {
	XueShengID   int    `json:"xueShengId"`
	XueShengMing string `json:"xueShengMing"`
	DangQian     int    `json:"dangQian"`
	LeiJiHuoDe   int    `json:"leiJiHuoDe"`
	LeiJiXiaoFei int    `json:"leiJiXiaoFei"`
	DengJi       string `json:"dengJi"`
}

// JiFenJournal 积分流水
type JiFenJournal struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	YiDong     int    `json:"yiDong"`
	LeiXing    string `json:"leiXing"`
	BeiZhu     string `json:"beiZhu"`
	RiQi       string `json:"riQi"`
}

// JiFenJournalRow 流水列表一行，带学员名与正负展示
type JiFenJournalRow struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	XueShengMing string `json:"xueShengMing"`
	YiDong     int    `json:"yiDong"`
	LeiXing    string `json:"leiXing"`
	BeiZhu     string `json:"beiZhu"`
	RiQi       string `json:"riQi"`
}

// JiFenJieKuan 加扣分结算，账户不存在就先开户
type JiFenJieKuan struct {
	OK        bool   `json:"ok"`
	Msg       string `json:"msg"`
	XueShengID int   `json:"xueShengId"`
	YiDong    int    `json:"yiDong"`
	DangQian  int    `json:"dangQian"`
}

// ChengZhang 成长值
type ChengZhang struct {
	XueShengID int     `json:"xueShengId"`
	Zhi        float64 `json:"zhi"`
}

// ChengZhangRow 成长值列表一行，带学员名与等级
type ChengZhangRow struct {
	XueShengID int     `json:"xueShengId"`
	XueShengMing string `json:"xueShengMing"`
	Zhi        float64 `json:"zhi"`
	DengJi     string `json:"dengJi"`
	JinDu      float64 `json:"jinDu"`
}

// ShengJiTiaoJian 升级进度：距离下一级还差多少成长值
type ShengJiTiaoJian struct {
	DangQianDengJi string  `json:"dangQianDengJi"`
	XiaYiDengJi    string  `json:"xiaYiDengJi"`
	YaoHao         float64 `json:"yaoHao"`
	YiYou          float64 `json:"yiYou"`
}

// DengJiChuKou 等级门槛表，低于第一个门槛就是学习新秀
var DengJieChuKou = []struct {
	Fen    float64
	DengJi string
}{
	{100, "勤学之星"},
	{300, "学霸达人"},
	{600, "学习标兵"},
	{1000, "学习大师"},
}

// XiaYiDengJiOf 下一级名称
func XiaYiDengJiOf(zhi float64) string {
	for _, c := range DengJieChuKou {
		if zhi < c.Fen {
			return c.DengJi
		}
	}
	return "满级"
}

// JinDuOf 升级进度百分比
func JinDuOf(zhi float64) float64 {
	xiaYi := XiaYiDengJiOf(zhi)
	for _, c := range DengJieChuKou {
		if c.DengJi == xiaYi {
			if c.Fen == 0 {
				return 100
			}
			p := zhi / c.Fen * 100
			if p > 100 {
				p = 100
			}
			return p
		}
	}
	// 已经是最高级
	return 100
}

// YaoHaoOf 距离下一级还差多少成长值
func YaoHaoOf(zhi float64) float64 {
	xiaYi := XiaYiDengJiOf(zhi)
	for _, c := range DengJieChuKou {
		if c.DengJi == xiaYi {
			left := c.Fen - zhi
			if left < 0 {
				left = 0
			}
			return left
		}
	}
	return 0
}
