package model

// BaoGao 学习报告
type BaoGao struct {
	ID            int    `json:"id"`
	XueShengID    int    `json:"xueShengId"`
	ZhouQi        string `json:"zhouQi"`
	ShengChengRiQi string `json:"shengChengRiQi"`
	TuiSongStatus string `json:"tuiSongStatus"`
}

func (b *BaoGao) CheckAdd() string {
	if b.XueShengID <= 0 {
		return "先选一个学员"
	}
	if b.ZhouQi == "" {
		return "报告周期不能为空"
	}
	return ""
}

func (b *BaoGao) CheckUpdate() string {
	if b.ID <= 0 {
		return "要改的报告不存在"
	}
	if b.XueShengID <= 0 {
		return "先选一个学员"
	}
	if b.ZhouQi == "" {
		return "报告周期不能为空"
	}
	return ""
}

// BaoGaoRow 报告列表一行，带学员名与周期小结
type BaoGaoRow struct {
	ID            int    `json:"id"`
	XueShengID    int    `json:"xueShengId"`
	XueShengMing string `json:"xueShengMing"`
	ZhouQi        string `json:"zhouQi"`
	ShengChengRiQi string `json:"shengChengRiQi"`
	TuiSongStatus string `json:"tuiSongStatus"`
	XiaoGuo       string `json:"xiaoGuo"`
}

// BaoGaoTuiSong 推送状态选项
var BaoGaoTuiSongOptions = []string{"待推送", "已推送"}

// BaoGaoShengCheng 生成报告时算的小结
type BaoGaoShengCheng struct {
	ZhouQi          string  `json:"zhouQi"`
	QiandaoTianShu  int     `json:"qiandaoTianShu"`
	LianXuDaKaZuiDa int     `json:"lianXuDaKaZuiDa"`
	ZongShiChang    float64 `json:"zongShiChang"`
	ZuoyeWanCheng   int     `json:"zuoyeWanCheng"`
	ZuoyeZongShu    int     `json:"zuoyeZongShu"`
	DangQianJiFen  int     `json:"dangQianJiFen"`
	DangQianDengJi string  `json:"dangQianDengJi"`
}

// HaiBao 成果分享海报
type HaiBao struct {
	ID              int    `json:"id"`
	XueShengID      int    `json:"xueShengId"`
	MingCheng       string `json:"mingCheng"`
	ShengChengShiJian string `json:"shengChengShiJian"`
	FenXiangStatus  string `json:"fenXiangStatus"`
}

func (h *HaiBao) CheckAdd() string {
	if h.XueShengID <= 0 {
		return "先选一个学员"
	}
	if h.MingCheng == "" {
		return "海报标题不能为空"
	}
	return ""
}

func (h *HaiBao) CheckUpdate() string {
	if h.ID <= 0 {
		return "要改的海报不存在"
	}
	if h.XueShengID <= 0 {
		return "先选一个学员"
	}
	if h.MingCheng == "" {
		return "海报标题不能为空"
	}
	return ""
}

// HaiBaoRow 海报列表一行，带学员名与海报文案
type HaiBaoRow struct {
	ID              int    `json:"id"`
	XueShengID      int    `json:"xueShengId"`
	XueShengMing    string `json:"xueShengMing"`
	MingCheng       string `json:"mingCheng"`
	ShengChengShiJian string `json:"shengChengShiJian"`
	FenXiangStatus  string `json:"fenXiangStatus"`
	WenAn           string `json:"wenAn"`
}

// HaiBaoShengCheng 生成海报时写的文案
type HaiBaoShengCheng struct {
	WenAn    string `json:"wenAn"`
	LianXuDaKa int `json:"lianXuDaKa"`
	KechengShu int `json:"kechengShu"`
	ZongShiChang float64 `json:"zongShiChang"`
}

// HaiBaoFenXiangStatusOptions 分享状态选项
var HaiBaoFenXiangStatusOptions = []string{"待分享", "已分享"}

// ZhuLi 好友助力
type ZhuLi struct {
	ID          int    `json:"id"`
	XueShengID  int    `json:"xueShengId"`
	ZhuLiRen    string `json:"zhuLiRen"`
	ZhuLiShiJian string `json:"zhuLiShiJian"`
	ZhuLiJiFen  int    `json:"zhuLiJiFen"`
}

func (z *ZhuLi) CheckAdd() string {
	if z.XueShengID <= 0 {
		return "先选一个学员"
	}
	if z.ZhuLiRen == "" {
		return "助力人不能为空"
	}
	if z.ZhuLiJiFen <= 0 {
		return "助力积分要大于0"
	}
	if z.ZhuLiJiFen > 50 {
		return "单次助力最多50积分"
	}
	return ""
}

func (z *ZhuLi) CheckUpdate() string {
	if z.ID <= 0 {
		return "要改的助力记录不存在"
	}
	if z.XueShengID <= 0 {
		return "先选一个学员"
	}
	if z.ZhuLiRen == "" {
		return "助力人不能为空"
	}
	return ""
}

// ZhuLiRow 助力列表一行，带学员名
type ZhuLiRow struct {
	ID          int    `json:"id"`
	XueShengID  int    `json:"xueShengId"`
	XueShengMing string `json:"xueShengMing"`
	ZhuLiRen    string `json:"zhuLiRen"`
	ZhuLiShiJian string `json:"zhuLiShiJian"`
	ZhuLiJiFen  int    `json:"zhuLiJiFen"`
}
