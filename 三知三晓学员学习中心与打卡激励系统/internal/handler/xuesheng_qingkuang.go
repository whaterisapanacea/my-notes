package handler

import (
	"net/http"
	"sanxiao/internal/dao"
)

// ChaXunXueShengQingKuang 老师端：学员学习情况一览
func ChaXunXueShengQingKuang(w http.ResponseWriter, r *http.Request) {
	ye, daXiao := quYeQuanBu(r)
	rows, total, err := dao.ChaXunXueShengQingKuang(
		quCanShu(r, "mingCheng"), ye, daXiao)
	if err != nil {
		huiXian(w, 500, cuoWuMsg("查询失败："+err.Error()))
		return
	}
	huiXian(w, 200, quBiaoGe{Total: total, List: rows})
}
