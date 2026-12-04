package service

import (
	"fmt"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
)

// ShiYongBuQianCard 用补签卡补一天的到：卡要用、日期要能补、当天没签过
func ShiYongBuQianCard(xueShengID int, kaHao string, riQi string) (*model.BuQianShiYong, error) {
	if xueShengID <= 0 {
		return &model.BuQianShiYong{OK: false, Msg: "先选一个学员"}, nil
	}
	if kaHao == "" {
		return &model.BuQianShiYong{OK: false, Msg: "卡号不能为空"}, nil
	}
	if riQi == "" {
		return &model.BuQianShiYong{OK: false, Msg: "要补哪一天"}, nil
	}
	// 只能补昨天及以前的
	if riQi > model.RiQiZuoHou() {
		return &model.BuQianShiYong{
			OK: false, Msg: "只能补昨天及以前的日子",
		}, nil
	}
	// 这一天没签过才能补
	yiCun, err := dao.YiCunZaiQiandao(xueShengID, riQi)
	if err != nil {
		return nil, err
	}
	if yiCun {
		return &model.BuQianShiYong{
			OK: false, Msg: "这一天已经签过了，不用补",
		}, nil
	}
	// 卡要存在且还有余量
	rows, err := dao.QuanBuChaXun(
		"SELECT id FROM buqian WHERE xue_sheng_id=? AND ka_hao=? AND shu_liang>0",
		[]any{xueShengID, kaHao})
	if err != nil {
		return nil, err
	}
	if len(rows) == 0 {
		return &model.BuQianShiYong{
			OK: false, Msg: "没有这张可用的补签卡",
		}, nil
	}
	cardID := toI(rows[0]["id"])
	if err := dao.ShiYongBuQianCard(cardID); err != nil {
		return &model.BuQianShiYong{OK: false, Msg: err.Error()}, nil
	}
	// 补签也走签到结算：积分、里程碑一样算
	js, err := QiandaoJieSuan(xueShengID, riQi)
	if err != nil {
		return nil, err
	}
	if !js.OK {
		return &model.BuQianShiYong{OK: false, Msg: js.Msg}, nil
	}
	return &model.BuQianShiYong{
		OK: true, Msg: js.Msg,
		XueShengID: xueShengID, RiQi: riQi,
		KuShu:      js.LianXuDaKa,
	}, nil
}

// DuiHuanJieSuan 兑换商品：校验商品与积分，然后走 dao 的事务
func DuiHuanJieSuan(xueShengID, shangPinID int) (*model.DuiHuanJieSuan, error) {
	if xueShengID <= 0 {
		return &model.DuiHuanJieSuan{OK: false, Msg: "先选一个学员"}, nil
	}
	if shangPinID <= 0 {
		return &model.DuiHuanJieSuan{OK: false, Msg: "先选一个商品"}, nil
	}
	sp, err := dao.DaoShangCheng(shangPinID)
	if err != nil {
		return nil, err
	}
	if sp == nil {
		return &model.DuiHuanJieSuan{OK: false, Msg: "商品不存在"}, nil
	}
	return dao.XiaoHaoDuiHuan(xueShengID, shangPinID)
}

// TuSongBaoGao 推送学习报告，改状态并写一条流水说明
func TuSongBaoGao(id int) error {
	b, err := dao.DaoBaoGao(id)
	if err != nil {
		return err
	}
	if b == nil {
		return fmt.Errorf("报告不存在")
	}
	if err := dao.TuiSongBaoGao(id); err != nil {
		return err
	}
	// 推送也记一条流水，方便对账
	_, _ = dao.TianJiaJiFenJournal(model.JiFenJournal{
		XueShengID: b.XueShengID, YiDong: 0,
		LeiXing: "学习报告", BeiZhu: "推送" + b.ZhouQi + "周期报告",
		RiQi: model.RiQiXianTian(),
	})
	return nil
}

// ShengChengHaiBao 生成海报：写文案、落库
func ShengChengHaiBao(xueShengID int, biaoTi string) (*model.HaiBao, error) {
	if xueShengID <= 0 {
		return nil, fmt.Errorf("先选一个学员")
	}
	wb, err := dao.HaiBaoWenAn(xueShengID)
	if err != nil {
		return nil, err
	}
	if biaoTi == "" {
		biaoTi = wb.WenAn
	}
	h := model.HaiBao{
		XueShengID: xueShengID, MingCheng: biaoTi,
		ShengChengShiJian: model.RiQiXianTian(),
		FenXiangStatus:    "待分享",
	}
	id, err := dao.TianJiaHaiBao(h)
	if err != nil {
		return nil, err
	}
	h.ID = id
	return &h, nil
}

// FenXiangHaiBao 海报标记为已分享
func FenXiangHaiBao(id int) error {
	h, err := dao.DaoHaiBao(id)
	if err != nil {
		return err
	}
	if h == nil {
		return fmt.Errorf("海报不存在")
	}
	h.FenXiangStatus = "已分享"
	return dao.GaiGaiHaiBao(*h)
}
