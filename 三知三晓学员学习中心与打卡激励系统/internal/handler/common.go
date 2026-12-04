package handler

import (
	"encoding/json"
	"net/http"
	"strconv"
)

// huiXian 写 JSON 响应
func huiXian(w http.ResponseWriter, code int, v any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(v)
}

// shuZuYiHou 把 JSON 数组里的值转成整数，空串按 0
func shuZuYiHou(s string) int {
	n, err := strconv.Atoi(s)
	if err != nil {
		return 0
	}
	return n
}

// quCanShu 从查询串取参数
func quCanShu(r *http.Request, key string) string {
	return r.URL.Query().Get(key)
}

// quYeQuanBu 分页参数，默认第1页每页10条
func quYeQuanBu(r *http.Request) (int, int) {
	ye := shuZuYiHou(quCanShu(r, "ye"))
	if ye < 1 {
		ye = 1
	}
	daXiao := shuZuYiHou(quCanShu(r, "daXiao"))
	if daXiao < 1 || daXiao > 100 {
		daXiao = 10
	}
	return ye, daXiao
}

// quBiaoGe 通用列表响应：{total, list}
type quBiaoGe struct {
	Total int `json:"total"`
	List  []map[string]any `json:"list"`
}

// xieXinShu 把 JSON 请求体读进结构体
func xieXinShu(r *http.Request, v any) error {
	dec := json.NewDecoder(r.Body)
	return dec.Decode(v)
}

// cuoWuMsg 错误信息包一层
func cuoWuMsg(msg string) map[string]any {
	return map[string]any{"ok": false, "msg": msg}
}
