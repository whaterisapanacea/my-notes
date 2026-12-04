package handler

import (
	"net/http"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
)

// ChaXunKeCheng 课程列表
func ChaXunKeCheng(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunKeCheng(
		quCanShu(r, "mingCheng"), quCanShu(r, "leiXing"),
		quCanShu(r, "zhuangTai"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaKeCheng 新增课程
func TianJiaKeCheng(w http.ResponseWriter, r *http.Request) {
	var k model.KeCheng
	if err := xieXinShu(r, &k); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := k.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaKeCheng(k)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiKeCheng 修改课程
func GaiGaiKeCheng(w http.ResponseWriter, r *http.Request) {
	var k model.KeCheng
	if err := xieXinShu(r, &k); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := k.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiKeCheng(k); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuKeCheng 删除课程
func ShanChuKeCheng(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuKeCheng(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunKeBiao 课表列表
func ChaXunKeBiao(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunKeBiao(
		shuZuYiHou(quCanShu(r, "keChengId")),
		quCanShu(r, "xingQi"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaKeBiao 新增课表条目
func TianJiaKeBiao(w http.ResponseWriter, r *http.Request) {
	var k model.KeBiao
	if err := xieXinShu(r, &k); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := k.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaKeBiao(k)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiKeBiao 修改课表条目
func GaiGaiKeBiao(w http.ResponseWriter, r *http.Request) {
	var k model.KeBiao
	if err := xieXinShu(r, &k); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := k.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiKeBiao(k); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuKeBiao 删除课表条目
func ShanChuKeBiao(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuKeBiao(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunRangXing 上课提醒列表
func ChaXunRangXing(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunRangXing(
		shuZuYiHou(quCanShu(r, "keChengId")),
		quCanShu(r, "zhuangTai"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaRangXing 新增上课提醒
func TianJiaRangXing(w http.ResponseWriter, r *http.Request) {
	var rg model.RangXing
	if err := xieXinShu(r, &rg); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := rg.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaRangXing(rg)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiRangXing 修改上课提醒
func GaiGaiRangXing(w http.ResponseWriter, r *http.Request) {
	var rg model.RangXing
	if err := xieXinShu(r, &rg); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := rg.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiRangXing(rg); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuRangXing 删除上课提醒
func ShanChuRangXing(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuRangXing(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunZuoYe 作业列表
func ChaXunZuoYe(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunZuoYe(
		shuZuYiHou(quCanShu(r, "keChengId")),
		quCanShu(r, "zhuangTai"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaZuoYe 新增作业
func TianJiaZuoYe(w http.ResponseWriter, r *http.Request) {
	var z model.ZuoYe
	if err := xieXinShu(r, &z); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := z.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaZuoYe(z)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiZuoYe 修改作业
func GaiGaiZuoYe(w http.ResponseWriter, r *http.Request) {
	var z model.ZuoYe
	if err := xieXinShu(r, &z); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := z.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiZuoYe(z); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuZuoYe 删除作业
func ShanChuZuoYe(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuZuoYe(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ChaXunLianXi 练习记录列表
func ChaXunLianXi(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunLianXi(
		shuZuYiHou(quCanShu(r, "keChengId")),
		quCanShu(r, "leiXing"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaLianXi 新增练习记录
func TianJiaLianXi(w http.ResponseWriter, r *http.Request) {
	var l model.LianXi
	if err := xieXinShu(r, &l); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := l.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaLianXi(l)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiLianXi 修改练习记录
func GaiGaiLianXi(w http.ResponseWriter, r *http.Request) {
	var l model.LianXi
	if err := xieXinShu(r, &l); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := l.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiLianXi(l); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuLianXi 删除练习记录
func ShanChuLianXi(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuLianXi(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// XuanZeKeCheng 课程下拉数据
func XuanZeKeCheng(w http.ResponseWriter, r *http.Request) {
	list, err := dao.QuanBuKeCheng()
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"list": list})
}
