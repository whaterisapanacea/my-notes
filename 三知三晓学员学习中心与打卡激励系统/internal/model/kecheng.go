package model

// KeCheng 我的课程
type KeCheng struct {
	ID        int    `json:"id"`
	MingCheng string `json:"mingCheng"`
	LeiXing   string `json:"leiXing"`
	RenDao    string `json:"renDao"`
	ShiJian   string `json:"shiJian"`
	DiFang    string `json:"diFang"`
	ZhuangTai string `json:"zhuangTai"`
}

func (k *KeCheng) CheckAdd() string {
	if k.MingCheng == "" {
		return "课程名不能为空"
	}
	return ""
}

func (k *KeCheng) CheckUpdate() string {
	if k.ID <= 0 {
		return "要改的课程不存在"
	}
	if k.MingCheng == "" {
		return "课程名不能为空"
	}
	return ""
}

// KeBiao 我的课表
type KeBiao struct {
	ID        int    `json:"id"`
	KeChengID int    `json:"keChengId"`
	XingQi    string `json:"xingQi"`
	JieCi     string `json:"jieCi"`
	JiaoShi   string `json:"jiaoShi"`
}

// KeBiaoRow 课表一行，带课程名方便直接展示
type KeBiaoRow struct {
	ID        int    `json:"id"`
	KeChengID int    `json:"keChengId"`
	XingQi    string `json:"xingQi"`
	JieCi     string `json:"jieCi"`
	JiaoShi   string `json:"jiaoShi"`
	KeMing    string `json:"keMing"`
	LeiXing   string `json:"leiXing"`
	RenDao    string `json:"renDao"`
}

func (k *KeBiao) CheckAdd() string {
	if k.KeChengID <= 0 {
		return "先选一个课程"
	}
	if k.XingQi == "" {
		return "星期不能为空"
	}
	return ""
}

func (k *KeBiao) CheckUpdate() string {
	if k.ID <= 0 {
		return "要改的课表条目不存在"
	}
	if k.KeChengID <= 0 {
		return "先选一个课程"
	}
	if k.XingQi == "" {
		return "星期不能为空"
	}
	return ""
}

// RangXing 上课提醒
type RangXing struct {
	ID        int    `json:"id"`
	KeChengID int    `json:"keChengId"`
	ShiJian   string `json:"shiJian"`
	FangShi   string `json:"fangShi"`
	ZhuangTai string `json:"zhuangTai"`
}

func (r *RangXing) CheckAdd() string {
	if r.KeChengID <= 0 {
		return "先选一个课程"
	}
	if r.ShiJian == "" {
		return "提醒时间不能为空"
	}
	return ""
}

func (r *RangXing) CheckUpdate() string {
	if r.ID <= 0 {
		return "要改的提醒不存在"
	}
	if r.KeChengID <= 0 {
		return "先选一个课程"
	}
	if r.ShiJian == "" {
		return "提醒时间不能为空"
	}
	return ""
}

// FangShiOptions 提醒方式选项
var FangShiOptions = []string{"站内提醒", "短信提醒", "家长提醒"}

// ZuoYe 作业任务
type ZuoYe struct {
	ID          int    `json:"id"`
	KeChengID   int    `json:"keChengId"`
	MingCheng   string `json:"mingCheng"`
	BuShuRiQi   string `json:"buShuRiQi"`
	JieZhiRiQi string `json:"jieZhiRiQi"`
	ZhuangTai   string `json:"zhuangTai"`
}

func (z *ZuoYe) CheckAdd() string {
	if z.KeChengID <= 0 {
		return "先选一个课程"
	}
	if z.MingCheng == "" {
		return "作业名称不能为空"
	}
	return ""
}

func (z *ZuoYe) CheckUpdate() string {
	if z.ID <= 0 {
		return "要改的作业不存在"
	}
	if z.KeChengID <= 0 {
		return "先选一个课程"
	}
	if z.MingCheng == "" {
		return "作业名称不能为空"
	}
	return ""
}

// LianXi 练习记录
type LianXi struct {
	ID        int     `json:"id"`
	KeChengID int     `json:"keChengId"`
	LeiXing   string  `json:"leiXing"`
	ShiChang  float64 `json:"shiChang"`
	DeFen     float64 `json:"deFen"`
	RiQi      string  `json:"riQi"`
}

func (l *LianXi) CheckAdd() string {
	if l.KeChengID <= 0 {
		return "先选一个课程"
	}
	if l.ShiChang < 0 {
		return "练习时长不能是负数"
	}
	if l.DeFen < 0 || l.DeFen > 100 {
		return "得分要在0到100之间"
	}
	return ""
}

func (l *LianXi) CheckUpdate() string {
	if l.ID <= 0 {
		return "要改的练习记录不存在"
	}
	if l.KeChengID <= 0 {
		return "先选一个课程"
	}
	if l.ShiChang < 0 {
		return "练习时长不能是负数"
	}
	return ""
}

// LeiXingOptions 练习类型选项
var LeiXingOptions = []string{"认读练习", "口算练习", "听力练习", "口语练习", "阅读练习"}

// ZuoYeZhuangTaiOptions 作业状态选项
var ZuoYeZhuangTaiOptions = []string{"未完成", "已完成", "已逾期"}
