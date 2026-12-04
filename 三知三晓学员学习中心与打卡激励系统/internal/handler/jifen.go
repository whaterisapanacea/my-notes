package handler

import (
	"net/http"
	"sanxiao/internal/dao"
)

// ChaXunJiFen 积分账户列表
func ChaXunJiFen(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunJiFen(
		quCanShu(r, "mingCheng"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// ChaXunJiFenJournal 积分流水列表
func ChaXunJiFenJournal(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunJiFenJournal(
		shuZuYiHou(quCanShu(r, "xueShengId")), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// ChaXunChengZhang 成长值与等级列表
func ChaXunChengZhang(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunChengZhang(
		quCanShu(r, "mingCheng"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// DaoJiFenXiangQing 单个学员的积分详情
func DaoJiFenXiangQing(w http.ResponseWriter, r *http.Request) {
	xsID := shuZuYiHou(quCanShu(r, "xueShengId"))
	if xsID <= 0 {
		huiXian(w, 400, cuoWuMsg("先选一个学员"))
		return
	}
	acct, err := dao.DaoJiFenAccount(xsID)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	if acct == nil {
		huiXian(w, 200, map[string]any{
			"xueShengId": xsID, "dangQian": 0,
			"leiJiHuoDe": 0, "leiJiXiaoFei": 0,
			"dengJi": "学习新秀",
		})
		return
	}
	huiXian(w, 200, map[string]any{
		"xueShengId":   acct.XueShengID,
		"dangQian":     acct.DangQian,
		"leiJiHuoDe":   acct.LeiJiHuoDe,
		"leiJiXiaoFei": acct.LeiJiXiaoFei,
	})
}
