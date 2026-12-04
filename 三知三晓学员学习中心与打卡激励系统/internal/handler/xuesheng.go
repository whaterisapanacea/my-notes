package handler

import (
	"net/http"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
)

// ChaXunXueSheng 学员列表
func ChaXunXueSheng(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunXueSheng(
		quCanShu(r, "mingCheng"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaXueSheng 新增学员
func TianJiaXueSheng(w http.ResponseWriter, r *http.Request) {
	var x model.XueSheng
	if err := xieXinShu(r, &x); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := x.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaXueSheng(x)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{
		"ok": true, "msg": "加好了", "id": id,
	})
}

// GaiGaiXueSheng 修改学员
func GaiGaiXueSheng(w http.ResponseWriter, r *http.Request) {
	var x model.XueSheng
	if err := xieXinShu(r, &x); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := x.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiXueSheng(x); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuXueSheng 删除学员
func ShanChuXueSheng(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuXueSheng(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// XuanZeXuanXiang 学员下拉数据
func XuanZeXuanXiang(w http.ResponseWriter, r *http.Request) {
	list, err := dao.QuanBuXueSheng()
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"list": list})
}
