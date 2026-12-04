package handler

import (
	"net/http"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
)

// ChaXunJiaZhang 家长旁看列表
func ChaXunJiaZhang(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunJiaZhang(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "mingCheng"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaJiaZhang 新增旁看关系
func TianJiaJiaZhang(w http.ResponseWriter, r *http.Request) {
	var j model.BaiFangZhuanJia
	if err := xieXinShu(r, &j); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := j.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaJiaZhang(j)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiJiaZhang 修改旁看关系
func GaiGaiJiaZhang(w http.ResponseWriter, r *http.Request) {
	var j model.BaiFangZhuanJia
	if err := xieXinShu(r, &j); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := j.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiJiaZhang(j); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuJiaZhang 删除旁看关系
func ShanChuJiaZhang(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuJiaZhang(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunBaiFangPingLun 旁看留言列表
func ChaXunBaiFangPingLun(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunBaiFangPingLun(
		shuZuYiHou(quCanShu(r, "xueShengId")), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaBaiFangPingLun 新增旁看留言
func TianJiaBaiFangPingLun(w http.ResponseWriter, r *http.Request) {
	var p model.BaiFangPingLun
	if err := xieXinShu(r, &p); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := p.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaBaiFangPingLun(p)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiBaiFangPingLun 修改旁看留言
func GaiGaiBaiFangPingLun(w http.ResponseWriter, r *http.Request) {
	var p model.BaiFangPingLun
	if err := xieXinShu(r, &p); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := p.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiBaiFangPingLun(p); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuBaiFangPingLun 删除旁看留言
func ShanChuBaiFangPingLun(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuBaiFangPingLun(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// BaiFangXiangQing 旁看详情页数据
func BaiFangXiangQing(w http.ResponseWriter, r *http.Request) {
	xsID := shuZuYiHou(quCanShu(r, "xueShengId"))
	if xsID <= 0 {
		huiXian(w, 400, cuoWuMsg("先选一个学员"))
		return
	}
	xiangQing, err := dao.BaiFangXiangQingDao(xsID)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, xiangQing)
}
