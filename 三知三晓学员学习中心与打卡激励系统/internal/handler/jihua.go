package handler

import (
	"net/http"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
)

// ChaXunJiHua 学习计划列表
func ChaXunJiHua(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunJiHua(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "mingCheng"), quCanShu(r, "zhuangTai"),
		ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaJiHua 新增学习计划
func TianJiaJiHua(w http.ResponseWriter, r *http.Request) {
	var j model.JiHua
	if err := xieXinShu(r, &j); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := j.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaJiHua(j)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiJiHua 修改学习计划
func GaiGaiJiHua(w http.ResponseWriter, r *http.Request) {
	var j model.JiHua
	if err := xieXinShu(r, &j); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := j.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiJiHua(j); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuJiHua 删除学习计划
func ShanChuJiHua(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuJiHua(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunShiChang 学习时长记录列表
func ChaXunShiChang(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunShiChang(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		shuZuYiHou(quCanShu(r, "keChengId")), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaShiChang 新增学习时长记录
func TianJiaShiChang(w http.ResponseWriter, r *http.Request) {
	var s model.ShiChang
	if err := xieXinShu(r, &s); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := s.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaShiChang(s)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiShiChang 修改学习时长记录
func GaiGaiShiChang(w http.ResponseWriter, r *http.Request) {
	var s model.ShiChang
	if err := xieXinShu(r, &s); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := s.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiShiChang(s); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuShiChang 删除学习时长记录
func ShanChuShiChang(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuShiChang(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// TongJiShiChang 学习时长统计
func TongJiShiChang(w http.ResponseWriter, r *http.Request) {
	xsID := shuZuYiHou(quCanShu(r, "xueShengId"))
	if xsID <= 0 {
		huiXian(w, 400, cuoWuMsg("先选一个学员"))
		return
	}
	tj, err := dao.TongJiShiChang(xsID)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("统计失败："+err.Error()))
		return
	}
	huiXian(w, 200, tj)
}

// ChaXunMuBiao 阶段目标列表
func ChaXunMuBiao(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunMuBiao(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "mingCheng"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaMuBiao 新增阶段目标
func TianJiaMuBiao(w http.ResponseWriter, r *http.Request) {
	var m model.MuBiao
	if err := xieXinShu(r, &m); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := m.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaMuBiao(m)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiMuBiao 修改阶段目标
func GaiGaiMuBiao(w http.ResponseWriter, r *http.Request) {
	var m model.MuBiao
	if err := xieXinShu(r, &m); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := m.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiMuBiao(m); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuMuBiao 删除阶段目标
func ShanChuMuBiao(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuMuBiao(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}
