package model

// ShangCheng 商城商品
type ShangCheng struct {
	ID         int    `json:"id"`
	MingCheng string `json:"mingCheng"`
	XuYaoJiFen int    `json:"xuYaoJiFen"`
	KuCun      int    `json:"kuCun"`
	ZhuangTai  string `json:"zhuangTai"`
}

func (s *ShangCheng) CheckAdd() string {
	if s.MingCheng == "" {
		return "商品名称不能为空"
	}
	if s.XuYaoJiFen <= 0 {
		return "所需积分要大于0"
	}
	if s.KuCun < 0 {
		return "库存不能是负数"
	}
	return ""
}

func (s *ShangCheng) CheckUpdate() string {
	if s.ID <= 0 {
		return "要改的商品不存在"
	}
	if s.MingCheng == "" {
		return "商品名称不能为空"
	}
	if s.XuYaoJiFen <= 0 {
		return "所需积分要大于0"
	}
	return ""
}

// DuiHuan 积分兑换记录
type DuiHuan struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	ShangPinID int    `json:"shangPinId"`
	XiaoHao    int    `json:"xiaoHaoJiFen"`
	ShiJian    string `json:"shiJian"`
}

// DuiHuanRow 兑换记录一行，带商品名与学员名
type DuiHuanRow struct {
	ID         int    `json:"id"`
	XueShengID int    `json:"xueShengId"`
	XueShengMing string `json:"xueShengMing"`
	ShangPinID int    `json:"shangPinId"`
	ShangPinMing string `json:"shangPinMing"`
	XiaoHao    int    `json:"xiaoHaoJiFen"`
	ShiJian    string `json:"shiJian"`
}

// DuiHuanJieSuan 兑换结算
type DuiHuanJieSuan struct {
	OK         bool   `json:"ok"`
	Msg        string `json:"msg"`
	XueShengID int    `json:"xueShengId"`
	ShangPinMing string `json:"shangPinMing"`
	XiaoHao    int    `json:"xiaoHaoJiFen"`
	KuCun      int    `json:"kuCun"`
	DangQian   int    `json:"dangQian"`
}

// ShangChengZhuangTaiOptions 上下架状态选项
var ShangChengZhuangTaiOptions = []string{"上架", "下架"}
