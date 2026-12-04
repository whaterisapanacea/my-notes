package handler

import (
	"net/http"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
	"sanxiao/internal/service"
)

// ChaXunShangCheng 商城商品列表
func ChaXunShangCheng(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunShangCheng(
		quCanShu(r, "mingCheng"), quCanShu(r, "zhuangTai"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaShangCheng 新增商品
func TianJiaShangCheng(w http.ResponseWriter, r *http.Request) {
	var s model.ShangCheng
	if err := xieXinShu(r, &s); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := s.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaShangCheng(s)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiShangCheng 修改商品
func GaiGaiShangCheng(w http.ResponseWriter, r *http.Request) {
	var s model.ShangCheng
	if err := xieXinShu(r, &s); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := s.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiShangCheng(s); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuShangCheng 删除商品
func ShanChuShangCheng(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuShangCheng(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunDuiHuan 积分兑换记录列表
func ChaXunDuiHuan(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunDuiHuan(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		shuZuYiHou(quCanShu(r, "shangPinId")), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// DuiHuanDongZuo 学员兑换商品
func DuiHuanDongZuo(w http.ResponseWriter, r *http.Request) {
	var req struct {
		XueShengID  int `json:"xueShengId"`
		ShangPinID  int `json:"shangPinId"`
	}
	if err := xieXinShu(r, &req); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	js, err := service.DuiHuanJieSuan(req.XueShengID, req.ShangPinID)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("兑换失败："+err.Error()))
		return
	}
	huiXian(w, 200, js)
}
