package model

// JiHua 学习计划
type JiHua struct {
	ID       int    `json:"id"`
	XueShengID int  `json:"xueShengId"`
	MingCheng string `json:"mingCheng"`
	QiShi     string `json:"qiShi"`
	ZhiJie    string `json:"zhiJie"`
	MiaoShu   string `json:"miaoShu"`
	JinDu     int    `json:"jinDu"`
	ZhuangTai string `json:"zhuangTai"`
}

func (j *JiHua) CheckAdd() string {
	if j.XueShengID <= 0 {
		return "先选一个学员"
	}
	if j.MingCheng == "" {
		return "计划名称不能为空"
	}
	if j.JinDu < 0 || j.JinDu > 100 {
		return "进度要在0到100之间"
	}
	return ""
}

func (j *JiHua) CheckUpdate() string {
	if j.ID <= 0 {
		return "要改的计划不存在"
	}
	if j.XueShengID <= 0 {
		return "先选一个学员"
	}
	if j.MingCheng == "" {
		return "计划名称不能为空"
	}
	if j.JinDu < 0 || j.JinDu > 100 {
		return "进度要在0到100之间"
	}
	return ""
}

// ShiChang 学习时长记录
type ShiChang struct {
	ID        int     `json:"id"`
	XueShengID int     `json:"xueShengId"`
	KeChengID int     `json:"keChengId"`
	ShiChang  float64 `json:"shiChang"`
	RiQi      string  `json:"riQi"`
}

func (s *ShiChang) CheckAdd() string {
	if s.XueShengID <= 0 {
		return "先选一个学员"
	}
	if s.KeChengID <= 0 {
		return "先选一个课程"
	}
	if s.ShiChang <= 0 {
		return "学习时长要大于0"
	}
	return ""
}

func (s *ShiChang) CheckUpdate() string {
	if s.ID <= 0 {
		return "要改的时长记录不存在"
	}
	if s.XueShengID <= 0 {
		return "先选一个学员"
	}
	if s.ShiChang <= 0 {
		return "学习时长要大于0"
	}
	return ""
}

// ShiChangTongJi 时长统计结果
type ShiChangTongJi struct {
	XueShengID   int     `json:"xueShengId"`
	ZongShiChang float64 `json:"zongShiChang"`
	RiJunShiChang float64 `json:"riJunShiChang"`
	RiQiShu      int     `json:"riQiShu"`
}

// MuBiao 阶段目标
type MuBiao struct {
	ID         int     `json:"id"`
	XueShengID int     `json:"xueShengId"`
	MingCheng  string  `json:"mingCheng"`
	JieDuan    string  `json:"jieDuan"`
	ZhiBiao    string  `json:"zhiBiao"`
	MuBiaoZhi  float64 `json:"muBiaoZhi"`
	DangQianZhi float64 `json:"dangQianZhi"`
}

// DaChengDu 达成度百分比，后端算好给前端
type DaChengDu struct {
	ID       int     `json:"id"`
	DaChengDu float64 `json:"daChengDu"`
	HuoDeLe  bool    `json:"huoDeLe"`
}

func (m *MuBiao) CheckAdd() string {
	if m.XueShengID <= 0 {
		return "先选一个学员"
	}
	if m.MingCheng == "" {
		return "目标名称不能为空"
	}
	if m.MuBiaoZhi <= 0 {
		return "目标值要大于0"
	}
	return ""
}

func (m *MuBiao) CheckUpdate() string {
	if m.ID <= 0 {
		return "要改的目标不存在"
	}
	if m.XueShengID <= 0 {
		return "先选一个学员"
	}
	if m.MingCheng == "" {
		return "目标名称不能为空"
	}
	if m.MuBiaoZhi <= 0 {
		return "目标值要大于0"
	}
	return ""
}

// JiHuaZhuangTaiOptions 计划状态选项
var JiHuaZhuangTaiOptions = []string{"进行中", "已完成", "已搁置"}
