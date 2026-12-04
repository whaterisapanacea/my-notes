package handler

import (
	"net/http"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
)

// ChaXunXiangZhang 勋章列表
func ChaXunXiangZhang(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunXiangZhang(
		quCanShu(r, "mingCheng"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaXiangZhang 新增勋章
func TianJiaXiangZhang(w http.ResponseWriter, r *http.Request) {
	var x model.XiangZhang
	if err := xieXinShu(r, &x); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := x.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaXiangZhang(x)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiXiangZhang 修改勋章
func GaiGaiXiangZhang(w http.ResponseWriter, r *http.Request) {
	var x model.XiangZhang
	if err := xieXinShu(r, &x); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := x.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiXiangZhang(x); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuXiangZhang 删除勋章
func ShanChuXiangZhang(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuXiangZhang(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunXiangZhangHonor 勋章获得记录列表
func ChaXunXiangZhangHonor(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunXiangZhangHonor(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		shuZuYiHou(quCanShu(r, "xiangZhangId")), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// ShanChuXiangZhangHonor 删除获得记录
func ShanChuXiangZhangHonor(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuXiangZhangHonor(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}
