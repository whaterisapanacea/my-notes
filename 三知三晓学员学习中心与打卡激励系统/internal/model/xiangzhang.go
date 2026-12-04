package model

// XiangZhang 勋章
type XiangZhang struct {
	ID           int    `json:"id"`
	MingCheng    string `json:"mingCheng"`
	TuBiao       string `json:"tuBiao"`
	TiaoJian     string `json:"tiaoJian"`
	FaFangRenShu int    `json:"faFangRenShu"`
}

func (x *XiangZhang) CheckAdd() string {
	if x.MingCheng == "" {
		return "勋章名称不能为空"
	}
	return ""
}

func (x *XiangZhang) CheckUpdate() string {
	if x.ID <= 0 {
		return "要改的勋章不存在"
	}
	if x.MingCheng == "" {
		return "勋章名称不能为空"
	}
	return ""
}

// XiangZhangHonor 勋章获得记录
type XiangZhangHonor struct {
	ID           int    `json:"id"`
	XueShengID   int    `json:"xueShengId"`
	XiangZhangID int    `json:"xiangZhangId"`
	RiQi         string `json:"riQi"`
}

// XiangZhangHonorRow 获得记录一行，带勋章名与学员名
type XiangZhangHonorRow struct {
	ID             int    `json:"id"`
	XueShengID     int    `json:"xueShengId"`
	XueShengMing   string `json:"xueShengMing"`
	XiangZhangID   int    `json:"xiangZhangId"`
	XiangZhangMing string `json:"xiangZhangMing"`
	RiQi           string `json:"riQi"`
}

// XiangZhangHuoDe 勋章发放结算
type XiangZhangHuoDe struct {
	OK         bool   `json:"ok"`
	Msg        string `json:"msg"`
	XueShengID int    `json:"xueShengId"`
	MingCheng  string `json:"mingCheng"`
	ChongFu    bool   `json:"chongFu"`
}

// TuBiaoOptions 勋章图标选项
var TuBiaoOptions = []string{"star", "medal", "coin", "heart", "book", "trophy"}
