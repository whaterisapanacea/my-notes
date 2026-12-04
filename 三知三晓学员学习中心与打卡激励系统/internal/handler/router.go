package handler

import (
	"net/http"
	"path/filepath"
)


// Register 全部接口路由，路径用短拼音
func Register(mux *http.ServeMux) {
	// 学员
	mux.HandleFunc("/xuesheng/list", ChaXunXueSheng)
	mux.HandleFunc("/xuesheng/qingkuang", ChaXunXueShengQingKuang)
	mux.HandleFunc("/xuesheng/add", TianJiaXueSheng)
	mux.HandleFunc("/xuesheng/update", GaiGaiXueSheng)
	mux.HandleFunc("/xuesheng/delete", ShanChuXueSheng)
	mux.HandleFunc("/xuesheng/xuanze", XuanZeXuanXiang)

	// 我的课程与课表
	mux.HandleFunc("/kecheng/list", ChaXunKeCheng)
	mux.HandleFunc("/kecheng/add", TianJiaKeCheng)
	mux.HandleFunc("/kecheng/update", GaiGaiKeCheng)
	mux.HandleFunc("/kecheng/delete", ShanChuKeCheng)
	mux.HandleFunc("/kebiao/list", ChaXunKeBiao)
	mux.HandleFunc("/kebiao/add", TianJiaKeBiao)
	mux.HandleFunc("/kebiao/update", GaiGaiKeBiao)
	mux.HandleFunc("/kebiao/delete", ShanChuKeBiao)

	// 上课提醒
	mux.HandleFunc("/rangxing/list", ChaXunRangXing)
	mux.HandleFunc("/rangxing/add", TianJiaRangXing)
	mux.HandleFunc("/rangxing/update", GaiGaiRangXing)
	mux.HandleFunc("/rangxing/delete", ShanChuRangXing)

	// 作业与练习
	mux.HandleFunc("/zuoye/list", ChaXunZuoYe)
	mux.HandleFunc("/zuoye/add", TianJiaZuoYe)
	mux.HandleFunc("/zuoye/update", GaiGaiZuoYe)
	mux.HandleFunc("/zuoye/delete", ShanChuZuoYe)
	mux.HandleFunc("/lianxi/list", ChaXunLianXi)
	mux.HandleFunc("/lianxi/add", TianJiaLianXi)
	mux.HandleFunc("/lianxi/update", GaiGaiLianXi)
	mux.HandleFunc("/lianxi/delete", ShanChuLianXi)

	// 学习计划与时长
	mux.HandleFunc("/jihua/list", ChaXunJiHua)
	mux.HandleFunc("/jihua/add", TianJiaJiHua)
	mux.HandleFunc("/jihua/update", GaiGaiJiHua)
	mux.HandleFunc("/jihua/delete", ShanChuJiHua)
	mux.HandleFunc("/shichang/list", ChaXunShiChang)
	mux.HandleFunc("/shichang/add", TianJiaShiChang)
	mux.HandleFunc("/shichang/update", GaiGaiShiChang)
	mux.HandleFunc("/shichang/delete", ShanChuShiChang)
	mux.HandleFunc("/shichang/tongji", TongJiShiChang)

	// 阶段目标
	mux.HandleFunc("/mubiao/list", ChaXunMuBiao)
	mux.HandleFunc("/mubiao/add", TianJiaMuBiao)
	mux.HandleFunc("/mubiao/update", GaiGaiMuBiao)
	mux.HandleFunc("/mubiao/delete", ShanChuMuBiao)

	// 签到与补签
	mux.HandleFunc("/qiandao/list", ChaXunQiandao)
	mux.HandleFunc("/qiandao/daka", QiandaoDongZuo)
	mux.HandleFunc("/qiandao/delete", ShanChuQiandao)
	mux.HandleFunc("/buqian/list", ChaXunBuQian)
	mux.HandleFunc("/buqian/add", TianJiaBuQian)
	mux.HandleFunc("/buqian/update", GaiGaiBuQian)
	mux.HandleFunc("/buqian/delete", ShanChuBuQian)
	mux.HandleFunc("/buqian/shiyong", ShiYongBuQianCard)

	// 签到奖励与积分
	mux.HandleFunc("/jiangli/list", ChaXunJiangLi)
	mux.HandleFunc("/jiangli/add", TianJiaJiangLi)
	mux.HandleFunc("/jiangli/update", GaiGaiJiangLi)
	mux.HandleFunc("/jiangli/delete", ShanChuJiangLi)
	mux.HandleFunc("/jifen/list", ChaXunJiFen)
	mux.HandleFunc("/jifen/journal", ChaXunJiFenJournal)
	mux.HandleFunc("/jifen/xiangqing", DaoJiFenXiangQing)

	// 成长值等级
	mux.HandleFunc("/chengzhang/list", ChaXunChengZhang)

	// 勋章
	mux.HandleFunc("/xiangzhang/list", ChaXunXiangZhang)
	mux.HandleFunc("/xiangzhang/add", TianJiaXiangZhang)
	mux.HandleFunc("/xiangzhang/update", GaiGaiXiangZhang)
	mux.HandleFunc("/xiangzhang/delete", ShanChuXiangZhang)
	mux.HandleFunc("/xiangzhang/honor", ChaXunXiangZhangHonor)
	mux.HandleFunc("/xiangzhang/honor/delete", ShanChuXiangZhangHonor)

	// 商城与兑换
	mux.HandleFunc("/shangcheng/list", ChaXunShangCheng)
	mux.HandleFunc("/shangcheng/add", TianJiaShangCheng)
	mux.HandleFunc("/shangcheng/update", GaiGaiShangCheng)
	mux.HandleFunc("/shangcheng/delete", ShanChuShangCheng)
	mux.HandleFunc("/duihuan/list", ChaXunDuiHuan)
	mux.HandleFunc("/duihuan/dahui", DuiHuanDongZuo)

	// 家长旁看
	mux.HandleFunc("/jiazhang/list", ChaXunJiaZhang)
	mux.HandleFunc("/jiazhang/add", TianJiaJiaZhang)
	mux.HandleFunc("/jiazhang/update", GaiGaiJiaZhang)
	mux.HandleFunc("/jiazhang/delete", ShanChuJiaZhang)
	mux.HandleFunc("/jiazhang/pinglun", ChaXunBaiFangPingLun)
	mux.HandleFunc("/jiazhang/pinglun/add", TianJiaBaiFangPingLun)
	mux.HandleFunc("/jiazhang/pinglun/update", GaiGaiBaiFangPingLun)
	mux.HandleFunc("/jiazhang/pinglun/delete", ShanChuBaiFangPingLun)
	mux.HandleFunc("/jiazhang/xiangqing", BaiFangXiangQing)

	// 学习报告
	mux.HandleFunc("/baogao/list", ChaXunBaoGao)
	mux.HandleFunc("/baogao/add", TianJiaBaoGao)
	mux.HandleFunc("/baogao/update", GaiGaiBaoGao)
	mux.HandleFunc("/baogao/delete", ShanChuBaoGao)
	mux.HandleFunc("/baogao/tuisong", TuiSongBaoGao)

	// 成果分享海报
	mux.HandleFunc("/haibao/list", ChaXunHaiBao)
	mux.HandleFunc("/haibao/add", TianJiaHaiBao)
	mux.HandleFunc("/haibao/update", GaiGaiHaiBao)
	mux.HandleFunc("/haibao/delete", ShanChuHaiBao)
	mux.HandleFunc("/haibao/shengcheng", ShengChengHaiBaoDongZuo)
	mux.HandleFunc("/haibao/fenxiang", FenXiangHaiBaoDongZuo)

	// 好友助力
	mux.HandleFunc("/zhuli/list", ChaXunZhuLi)
	mux.HandleFunc("/zhuli/add", TianJiaZhuLi)
	mux.HandleFunc("/zhuli/update", GaiGaiZhuLi)
	mux.HandleFunc("/zhuli/delete", ShanChuZhuLi)

	// 下拉数据源
	mux.HandleFunc("/xuanzhe/kecheng", XuanZeKeCheng)

	// 首页与静态资源：优先用打进 exe 的嵌入目录，没有才读磁盘
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if StaticFS != nil {
			http.FileServer(http.FS(StaticFS)).ServeHTTP(w, r)
			return
		}
		if r.URL.Path == "/" {
			serveFile(w, r, "static/index.html")
			return
		}
		serveFile(w, r, filepath.Join("static", r.URL.Path))
	})
}
