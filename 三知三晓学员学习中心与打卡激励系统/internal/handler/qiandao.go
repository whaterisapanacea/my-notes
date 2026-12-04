package handler

import (
	"net/http"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
	"sanxiao/internal/service"
)

// ChaXunQiandao 每日签到列表
func ChaXunQiandao(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunQiandao(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "riQiKaiShi"), quCanShu(r, "riQiJieShu"),
		ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// QiandaoDongZuo 学员签到
func QiandaoDongZuo(w http.ResponseWriter, r *http.Request) {
	var req struct {
		XueShengID int    `json:"xueShengId"`
		RiQi       string `json:"riQi"`
	}
	if err := xieXinShu(r, &req); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	js, err := service.QiandaoJieSuan(req.XueShengID, req.RiQi)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("签到失败："+err.Error()))
		return
	}
	huiXian(w, 200, js)
}

// ShanChuQiandao 删除签到记录
func ShanChuQiandao(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuQiandao(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunBuQian 补签卡列表
func ChaXunBuQian(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunBuQian(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "kaHao"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaBuQian 新增补签卡
func TianJiaBuQian(w http.ResponseWriter, r *http.Request) {
	var b model.BuQian
	if err := xieXinShu(r, &b); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := b.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaBuQian(b)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiBuQian 修改补签卡
func GaiGaiBuQian(w http.ResponseWriter, r *http.Request) {
	var b model.BuQian
	if err := xieXinShu(r, &b); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := b.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiBuQian(b); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuBuQian 删除补签卡
func ShanChuBuQian(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuBuQian(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ShiYongBuQianCard 用补签卡补签到
func ShiYongBuQianCard(w http.ResponseWriter, r *http.Request) {
	var req struct {
		XueShengID int    `json:"xueShengId"`
		KaHao      string `json:"kaHao"`
		RiQi       string `json:"riQi"`
	}
	if err := xieXinShu(r, &req); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	js, err := service.ShiYongBuQianCard(req.XueShengID, req.KaHao, req.RiQi)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("补签失败："+err.Error()))
		return
	}
	huiXian(w, 200, js)
}

// ChaXunJiangLi 签到奖励列表
func ChaXunJiangLi(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunJiangLi(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "leiXing"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaJiangLi 新增签到奖励
func TianJiaJiangLi(w http.ResponseWriter, r *http.Request) {
	var j model.JiangLi
	if err := xieXinShu(r, &j); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := j.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaJiangLi(j)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiJiangLi 修改签到奖励
func GaiGaiJiangLi(w http.ResponseWriter, r *http.Request) {
	var j model.JiangLi
	if err := xieXinShu(r, &j); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := j.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiJiangLi(j); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuJiangLi 删除签到奖励
func ShanChuJiangLi(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuJiangLi(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}
