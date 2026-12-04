package main

import (
	"embed"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"net"
	"net/http"
	"os"
	"os/exec"
	"strings"
	"time"

	"sanxiao/internal/dao"
	"sanxiao/internal/handler"
)

// 静态页面与建库脚本全部打进 exe，单文件即可运行
//
//go:embed static schema.sql data.sql
var embedded embed.FS

func main() {
	// 数据目录默认 exe 同级的 data，开发时也可以用 -data 指到别处
	dataDir := flag.String("data", "data", "数据目录")
	flag.Parse()

	// 静态资源交给 handler，从嵌入目录读
	staticFS, err := fs.Sub(embedded, "static")
	if err != nil {
		cuoWuChuangKou("打包静态资源失败：" + err.Error())
		os.Exit(1)
	}
	handler.StaticFS = staticFS

	schemaSQL, err := embedded.ReadFile("schema.sql")
	if err != nil {
		cuoWuChuangKou("打包建表脚本失败：" + err.Error())
		os.Exit(1)
	}
	dataSQL, err := embedded.ReadFile("data.sql")
	if err != nil {
		cuoWuChuangKou("打包初始数据失败：" + err.Error())
		os.Exit(1)
	}

	if err := dao.Open(*dataDir); err != nil {
		cuoWuChuangKou("打开数据库失败：" + err.Error())
		os.Exit(1)
	}
	defer dao.GuanBi()
	if err := dao.YunXingShu(string(schemaSQL), string(dataSQL)); err != nil {
		cuoWuChuangKou("初始化数据库失败：" + err.Error())
		os.Exit(1)
	}

	mux := http.NewServeMux()
	handler.Register(mux)

	// 已经开着一份就直接开浏览器，不重复起服务
	if yiZaiYunXing(8080) {
		dakaiLiuLanQian("http://127.0.0.1:8080/")
		return
	}

	// 8080 被别的程序占了就往后找端口
	addrPort := findKongZaiDuanKou(8080)
	addr := "127.0.0.1:" + addrPort

	// 服务监听成功后自动打开浏览器，双击即用
	go func() {
		for i := 0; i < 40; i++ {
			time.Sleep(250 * time.Millisecond)
			resp, err := http.Get("http://" + addr + "/")
			if err == nil {
				resp.Body.Close()
				break
			}
		}
		dakaiLiuLanQian("http://" + addr + "/")
	}()

	if err := http.ListenAndServe(addr, mux); err != nil {
		cuoWuChuangKou("服务启动失败：" + err.Error())
		os.Exit(1)
	}
}

// yiZaiYunXing 探测 port 上是不是已经跑着本程序，重试几轮避免竞态
func yiZaiYunXing(port int) bool {
	for i := 0; i < 6; i++ {
		resp, err := http.Get(fmt.Sprintf("http://127.0.0.1:%d/", port))
		if err == nil {
			defer resp.Body.Close()
			body, rerr := io.ReadAll(resp.Body)
			if rerr == nil && strings.Contains(string(body), "三知三晓") {
				return true
			}
		}
		time.Sleep(400 * time.Millisecond)
	}
	return false
}

// findKongZaiDuanKou 从 kaiShi 起找一个能监听的端口
func findKongZaiDuanKou(kaiShi int) string {
	for p := kaiShi; p < kaiShi+20; p++ {
		ln, err := net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", p))
		if err == nil {
			ln.Close()
			return fmt.Sprintf("%d", p)
		}
	}
	return fmt.Sprintf("%d", kaiShi)
}

// dakaiLiuLanQian 用系统默认浏览器打开地址
func dakaiLiuLanQian(url string) {
	_ = exec.Command("cmd", "/c", "start", "", url).Start()
}

// cuoWuChuangKou 无窗口模式下用系统弹窗报错
func cuoWuChuangKou(msg string) {
	_ = exec.Command("powershell", "-NoProfile", "-Command",
		"Add-Type -AssemblyName PresentationFramework; "+
			"[System.Windows.MessageBox]::Show('"+msg+"', '三知三晓学员学习中心与打卡激励系统', 0, 48)").Start()
}
