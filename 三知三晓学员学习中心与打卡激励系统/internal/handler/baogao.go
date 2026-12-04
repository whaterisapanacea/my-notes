package handler

import (
	"net/http"
	"sanxiao/internal/dao"
	"sanxiao/internal/model"
	"sanxiao/internal/service"
)

// ChaXunBaoGao 学习报告列表
func ChaXunBaoGao(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunBaoGao(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "zhouQi"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaBaoGao 新增学习报告
func TianJiaBaoGao(w http.ResponseWriter, r *http.Request) {
	var b model.BaoGao
	if err := xieXinShu(r, &b); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := b.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaBaoGao(b)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiBaoGao 修改学习报告
func GaiGaiBaoGao(w http.ResponseWriter, r *http.Request) {
	var b model.BaoGao
	if err := xieXinShu(r, &b); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := b.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiBaoGao(b); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuBaoGao 删除学习报告
func ShanChuBaoGao(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuBaoGao(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// TuiSongBaoGao 推送学习报告
func TuiSongBaoGao(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := service.TuSongBaoGao(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "推送好了"})
}

// ChaXunHaiBao 成果分享海报列表
func ChaXunHaiBao(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunHaiBao(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "mingCheng"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaHaiBao 新增海报
func TianJiaHaiBao(w http.ResponseWriter, r *http.Request) {
	var h model.HaiBao
	if err := xieXinShu(r, &h); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := h.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaHaiBao(h)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "加好了", "id": id})
}

// GaiGaiHaiBao 修改海报
func GaiGaiHaiBao(w http.ResponseWriter, r *http.Request) {
	var h model.HaiBao
	if err := xieXinShu(r, &h); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := h.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiHaiBao(h); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuHaiBao 删除海报
func ShanChuHaiBao(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuHaiBao(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}

// ShengChengHaiBaoDongZuo 生成海报
func ShengChengHaiBaoDongZuo(w http.ResponseWriter, r *http.Request) {
	var req struct {
		XueShengID int    `json:"xueShengId"`
		BiaoTi     string `json:"biaoTi"`
	}
	if err := xieXinShu(r, &req); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	h, err := service.ShengChengHaiBao(req.XueShengID, req.BiaoTi)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("生成失败："+err.Error()))
		return
	}
	huiXian(w, 200, h)
}

// FenXiangHaiBaoDongZuo 海报标记已分享
func FenXiangHaiBaoDongZuo(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := service.FenXiangHaiBao(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "标记已分享"})
}

// ChaXunZhuLi 好友助力列表
func ChaXunZhuLi(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunZhuLi(
		shuZuYiHou(quCanShu(r, "xueShengId")),
		quCanShu(r, "zhuLiRen"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}

// TianJiaZhuLi 新增好友助力
func TianJiaZhuLi(w http.ResponseWriter, r *http.Request) {
	var z model.ZhuLi
	if err := xieXinShu(r, &z); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := z.CheckAdd(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	id, err := dao.TianJiaZhuLi(z)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("新增失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "助力记好了", "id": id})
}

// GaiGaiZhuLi 修改好友助力
func GaiGaiZhuLi(w http.ResponseWriter, r *http.Request) {
	var z model.ZhuLi
	if err := xieXinShu(r, &z); err != nil {
		huiXian(w, 400, cuoWuMsg("请求体格式不对"))
		return
	}
	if msg := z.CheckUpdate(); msg != "" {
		huiXian(w, 400, cuoWuMsg(msg))
		return
	}
	if err := dao.GaiGaiZhuLi(z); err != nil {
		huiXian(w, 500, cuoWuMsg("修改失败："+err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "改好了"})
}

// ShanChuZhuLi 删除好友助力
func ShanChuZhuLi(w http.ResponseWriter, r *http.Request) {
	id := shuZuYiHou(quCanShu(r, "id"))
	if err := dao.ShanChuZhuLi(id); err != nil {
		huiXian(w, 400, cuoWuMsg(err.Error()))
		return
	}
	huiXian(w, 200, map[string]any{"ok": true, "msg": "删好了"})
}
