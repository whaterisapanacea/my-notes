package model

import "fmt"

// XueSheng 学员
type XueSheng struct {
	ID      int    `json:"id"`
	MingCheng string `json:"mingCheng"`
	BanJi   string `json:"banJi"`
	XueNian string `json:"xueNian"`
}

func (x *XueSheng) CheckAdd() string {
	if x.MingCheng == "" {
		return "学员姓名不能为空"
	}
	return ""
}

func (x *XueSheng) CheckUpdate() string {
	if x.ID <= 0 {
		return "要改的学员不存在"
	}
	if x.MingCheng == "" {
		return "学员姓名不能为空"
	}
	return ""
}

// BaiFangZhuanJia 家长旁看
type BaiFangZhuanJia struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	MingCheng  string `json:"mingCheng"`
	QianXian   string `json:"quanXian"`
	ShengXiao  string `json:"shengXiaoRiQi"`
}

func (b *BaiFangZhuanJia) CheckAdd() string {
	if b.XueShengID <= 0 {
		return "先选一个学员"
	}
	if b.MingCheng == "" {
		return "家长称呼不能为空"
	}
	return ""
}

func (b *BaiFangZhuanJia) CheckUpdate() string {
	if b.ID <= 0 {
		return "要改的旁看关系不存在"
	}
	if b.XueShengID <= 0 {
		return "先选一个学员"
	}
	if b.MingCheng == "" {
		return "家长称呼不能为空"
	}
	return ""
}

// BaiFangMuBiao 旁看内容范围
var BaiFangMuBiao = []string{
	"全部内容", "学习报告", "打卡记录", "积分成长",
}

// BaiFangXianShi 旁看页展示的条目
type BaiFangXianShi struct {
	BanKuai string `json:"banKuai"`
	ZhuTi   string `json:"zhuTi"`
	NeiRong string `json:"neiRong"`
}

// BaiFangPingLun 旁看留言
type BaiFangPingLun struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	BaiFangID  int    `json:"baiFangId"`
	NeiRong   string `json:"neiRong"`
	PingLunRen string `json:"pingLunRen"`
	RiQi      string `json:"riQi"`
}

func (p *BaiFangPingLun) CheckAdd() string {
	if p.XueShengID <= 0 {
		return "先选一个学员"
	}
	if p.BaiFangID <= 0 {
		return "旁看关系不存在"
	}
	if p.NeiRong == "" {
		return "留言内容不能为空"
	}
	if len([]rune(p.NeiRong)) > 200 {
		return "留言太长，200字以内"
	}
	return ""
}

func (p *BaiFangPingLun) CheckUpdate() string {
	if p.ID <= 0 {
		return "要改的留言不存在"
	}
	if p.NeiRong == "" {
		return "留言内容不能为空"
	}
	return ""
}

// BaiFangXiangQing 旁看详情页数据
type BaiFangXiangQing struct {
	XueSheng     XueSheng      `json:"xueSheng"`
	BaiFang      BaiFangZhuanJia `json:"baiFang"`
	KechengShu   int           `json:"kechengShu"`
	QiandaoLianXu int          `json:"qiandaoLianXu"`
	DangQianJiFen int          `json:"dangQianJiFen"`
	ChengZhangZhi float64      `json:"chengzhangZhi"`
	DangQianDengJi string     `json:"dangQianDengJi"`
	BaogaoShu    int           `json:"baogaoShu"`
}

// DangQianDengJiOf 按成长值算等级名
func DangQianDengJiOf(zhi float64) string {
	switch {
	case zhi >= 1000:
		return "学习大师"
	case zhi >= 600:
		return "学习标兵"
	case zhi >= 300:
		return "学霸达人"
	case zhi >= 100:
		return "勤学之星"
	default:
		return "学习新秀"
	}
}

// BaiFangZongJie 旁看页底部小结
type BaiFangZongJie struct {
	WenTiShu     int `json:"wentishu"`
	DaoDaBiaoZhun string `json:"daodaBiaozhun"`
	YiJiChengJie string `json:"yijiChengjie"`
}

// BaiFangXingShi 写一条旁看展示条目
func BaiFangXingShi(banKuai, zhuTi, neiRong string) BaiFangXianShi {
	return BaiFangXianShi{banKuai, zhuTi, neiRong}
}

// BaiFangPingLunRow 一行留言
func BaiFangPingLunRow(p BaiFangPingLun) string {
	return fmt.Sprintf("%s：%s", p.PingLunRen, p.NeiRong)
}
