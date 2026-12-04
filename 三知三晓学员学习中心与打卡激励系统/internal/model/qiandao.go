package model

import "sort"

// Qiandao 每日签到
type Qiandao struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	RiQi       string `json:"riQi"`
	LianXuDaKa int    `json:"lianXuDaKa"`
	ZhuangTai  string `json:"zhuangTai"`
}

// QiandaoRow 签到列表一行，带学员名
type QiandaoRow struct {
	ID          int    `json:"id"`
	XueShengID  int    `json:"xueShengId"`
	XueShengMing string `json:"xueShengMing"`
	RiQi        string `json:"riQi"`
	LianXuDaKa  int    `json:"lianXuDaKa"`
	ZhuangTai   string `json:"zhuangTai"`
}

// QiandaoJieSuo 签到结算结果
type QiandaoJieSuo struct {
	OK             bool   `json:"ok"`
	Msg            string `json:"msg"`
	XueShengID     int    `json:"xueShengId"`
	RiQi           string `json:"riQi"`
	LianXuDaKa     int    `json:"lianXuDaKa"`
	DeJiangJiFen   int    `json:"deJiangJiFen"`
	HuoDeXiangZhang string `json:"huoDeXiangZhang"`
}

// BuQian 补签卡
type BuQian struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	KaHao      string `json:"kaHao"`
	ShuLiang   int    `json:"shuLiang"`
	ZhuangTai  string `json:"zhuangTai"`
}

func (b *BuQian) CheckAdd() string {
	if b.XueShengID <= 0 {
		return "先选一个学员"
	}
	if b.KaHao == "" {
		return "卡号不能为空"
	}
	if b.ShuLiang <= 0 {
		return "数量要大于0"
	}
	return ""
}

func (b *BuQian) CheckUpdate() string {
	if b.ID <= 0 {
		return "要改的补签卡不存在"
	}
	if b.XueShengID <= 0 {
		return "先选一个学员"
	}
	if b.KaHao == "" {
		return "卡号不能为空"
	}
	return ""
}

// BuQianShiYong 补签卡使用结算
type BuQianShiYong struct {
	OK        bool   `json:"ok"`
	Msg       string `json:"msg"`
	XueShengID int   `json:"xueShengId"`
	RiQi      string `json:"riQi"`
	KuShu     int    `json:"kuShu"`
}

// JiangLi 签到奖励
type JiangLi struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	LeiXing    string `json:"leiXing"`
	JiangFen   int    `json:"jiangFen"`
	FaFangRiQi string `json:"faFangRiQi"`
}

func (j *JiangLi) CheckAdd() string {
	if j.XueShengID <= 0 {
		return "先选一个学员"
	}
	if j.LeiXing == "" {
		return "奖励类型不能为空"
	}
	if j.JiangFen <= 0 {
		return "奖励积分要大于0"
	}
	return ""
}

func (j *JiangLi) CheckUpdate() string {
	if j.ID <= 0 {
		return "要改的奖励不存在"
	}
	if j.XueShengID <= 0 {
		return "先选一个学员"
	}
	if j.LeiXing == "" {
		return "奖励类型不能为空"
	}
	return ""
}

// JiangLeiOptions 奖励类型选项
var JiangLeiOptions = []string{
	"每日签到", "连续打卡7天", "连续打卡30天",
	"作业按时完成", "练习满分", "好友助力",
}

// DaKaJiangLi 里程碑规则：连续打卡天数 → 奖励积分与勋章
type DaKaJiangLi struct {
	ManzuRiShu int
	JiangFen   int
	XiangZhang string
}

var DaKaManZuBiao = []DaKaJiangLi{
	{7, 50, "坚持之星"},
	{30, 200, "学习小达人"},
}

// JiFenDanWei 每次签到给的积分
const JiFenDanWei = 10

// LianXuTuiSuan 连续打卡天数：列表升序，找到 danRi 的位置，从它往前逐天数
func LianXuTuiSuan(riQiList []string, danRi string) int {
	if len(riQiList) == 0 {
		return 0
	}
	// 调用方传进来的列表要保证升序
	sorted := make([]string, len(riQiList))
	copy(sorted, riQiList)
	sort.Strings(sorted)
	idx := -1
	for i, d := range sorted {
		if d == danRi {
			idx = i
			break
		}
	}
	if idx < 0 {
		return 0
	}
	n := 1
	cur := danRi
	for i := idx - 1; i >= 0; i-- {
		if sorted[i] == addDays(cur, -1) {
			n++
			cur = sorted[i]
		} else {
			break
		}
	}
	return n
}
