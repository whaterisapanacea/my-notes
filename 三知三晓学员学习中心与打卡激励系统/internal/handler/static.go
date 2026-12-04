package handler

import (
	"io/fs"
	"net/http"
)

// StaticFS 静态资源目录，main 用 embed 注入；nil 时退回磁盘
var StaticFS fs.FS

// serveFile 静态文件，交给标准库处理，自带防目录穿越
func serveFile(w http.ResponseWriter, r *http.Request, name string) {
	http.ServeFile(w, r, name)
}
