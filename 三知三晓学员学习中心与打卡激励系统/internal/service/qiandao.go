package service

import (
	"fmt"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
)

// QiandaoJieSuan 学员签到：先查重，再算连续天数，然后发积分、里程碑奖励与勋章
func QiandaoJieSuan(xueShengID int, riQi string) (*model.QiandaoJieSuo, error) {
	if xueShengID <= 0 {
		return &model.QiandaoJieSuo{OK: false, Msg: "先选一个学员"}, nil
	}
	if riQi == "" {
		riQi = model.RiQiXianTian()
	}
	// 同一天只能签一次
	yiCun, err := dao.YiCunZaiQiandao(xueShengID, riQi)
	if err != nil {
		return nil, err
	}
	if yiCun {
		return &model.QiandaoJieSuo{
			OK: false, Msg: "今天已经签过到了",
			XueShengID: xueShengID, RiQi: riQi,
		}, nil
	}
	// 这个学员的全部签到日期，把当天补上再算连续天数
	riQiList, err := dao.QuanBuQiandaoRiQi(xueShengID)
	if err != nil {
		return nil, err
	}
	fullList := append(riQiList, riQi)
	lianxu := model.LianXuTuiSuan(fullList, riQi)
	if lianxu == 0 {
		lianxu = 1
	}
	if _, err := dao.TianJiaQiandao(model.Qiandao{
		XueShengID: xueShengID, RiQi: riQi,
		LianXuDaKa: lianxu, ZhuangTai: "已签到",
	}); err != nil {
		return nil, err
	}
	// 每日签到积分
	deJiang := 0
	jk, err := dao.JieKuanJiFen(xueShengID, model.JiFenDanWei)
	if err != nil {
		return nil, err
	}
	if jk.OK {
		deJiang = model.JiFenDanWei
		if _, err := dao.TianJiaJiFenJournal(model.JiFenJournal{
			XueShengID: xueShengID, YiDong: model.JiFenDanWei,
			LeiXing: "每日签到", BeiZhu: "签到" + riQi,
			RiQi: riQi,
		}); err != nil {
			return nil, err
		}
		// 签到积分同步算成长值
		if err := dao.TianJiaChengZhang(xueShengID,
			float64(model.JiFenDanWei)); err != nil {
			return nil, err
		}
	}
	// 里程碑：连续打卡满7天、满30天，发积分和勋章
	// 已经发过的里程碑不重发，比如满30天时7天那份早就发过了
	xz := ""
	for _, mm := range model.DaKaManZuBiao {
		if lianxu < mm.ManzuRiShu {
			continue
		}
		leiXing := "连续打卡" + fmt.Sprint(mm.ManzuRiShu) + "天"
		if dao.YiFaJiang(xueShengID, leiXing) {
			continue
		}
		if _, err := dao.TianJiaJiangLi(model.JiangLi{
			XueShengID: xueShengID, LeiXing: leiXing,
			JiangFen: mm.JiangFen, FaFangRiQi: riQi,
		}); err != nil {
			return nil, err
		}
		if jk2, e := dao.JieKuanJiFen(xueShengID, mm.JiangFen); e == nil && jk2.OK {
			_, _ = dao.TianJiaJiFenJournal(model.JiFenJournal{
				XueShengID: xueShengID, YiDong: mm.JiangFen,
				LeiXing: leiXing, BeiZhu: "里程碑奖励", RiQi: riQi,
			})
			_ = dao.TianJiaChengZhang(xueShengID, float64(mm.JiangFen))
		}
		if mm.XiangZhang != "" {
			xz = mm.XiangZhang
			hongFaXiangZhang(xueShengID, mm.XiangZhang, riQi)
		}
	}
	msg := fmt.Sprintf("签到成功，连续%d天，积分+%d", lianxu, deJiang)
	if xz != "" {
		msg += "，获得勋章「" + xz + "」"
	}
	return &model.QiandaoJieSuo{
		OK: true, Msg: msg, XueShengID: xueShengID,
		RiQi: riQi, LianXuDaKa: lianxu,
		DeJiangJiFen: deJiang, HuoDeXiangZhang: xz,
	}, nil
}


// hongFaXiangZhang 发勋章：查定义、查重、写记录，没定义就跳过
func hongFaXiangZhang(xueShengID int, mingCheng string, riQi string) {
	rows, err := dao.QuanBuChaXun(
		"SELECT id, ming_cheng FROM xiangzhang WHERE ming_cheng=?",
		[]any{mingCheng})
	if err != nil || len(rows) == 0 {
		return
	}
	xzID := toI(rows[0]["id"])
	yiHuo, err := dao.YiHuoDeZheMeiXiangZhang(xueShengID, xzID)
	if err != nil || yiHuo {
		return
	}
	_, _ = dao.TianJiaXiangZhangHonor(xueShengID, xzID, riQi)
}

// toI dao 查询结果的 int 转换
func toI(v any) int {
	switch t := v.(type) {
	case int64:
		return int(t)
	case int:
		return t
	case []byte:
		var n int
		_, _ = fmt.Sscanf(string(t), "%d", &n)
		return n
	}
	return 0
}
