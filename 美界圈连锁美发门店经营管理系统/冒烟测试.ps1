# 美界圈系统 SQLite 版接口冒烟测试
$BASE = "http://localhost:8180"
$pass = 0
$fail = 0

function hit($name, $method, $url, $body) {
    try {
        if ($method -eq "GET") {
            $r = Invoke-RestMethod -Method Get -Uri "$BASE$url" -TimeoutSec 10
        } else {
            $r = Invoke-RestMethod -Method Post -Uri "$BASE$url" -Body $body -ContentType "application/json" -TimeoutSec 10
        }
        $script:pass++
        Write-Output "PASS  $name"
    } catch {
        $script:fail++
        Write-Output "FAIL  $name  ->  $($_.Exception.Message)"
    }
}

# 查询类
hit "门店列表"        "GET"  "/mendian/list"
hit "营业中门店"       "GET"  "/mendian/jingying"
hit "发型师分页"       "GET"  "/faxingshi/list?ye=1&daXiao=5"
hit "发型师全部"       "GET"  "/faxingshi/all"
hit "默认提成"        "GET"  "/faxingshi/moRenTiCheng?zhiJi=高级"
hit "项目列表"        "GET"  "/xiangmu/list?ye=1&daXiao=5"
hit "上架项目"        "GET"  "/xiangmu/shangjia"
hit "项目分类"        "GET"  "/xiangmu/fenlei"
hit "会员分页"        "GET"  "/huiyuan/list?ye=1&daXiao=5"
hit "会员全部"        "GET"  "/huiyuan/all"
hit "预约分页"        "GET"  "/yuyue/list?ye=1&daXiao=5"
hit "开单分页"        "GET"  "/kaidan/list?ye=1&daXiao=5"
hit "工单分页"        "GET"  "/gongdan/list?ye=1&daXiao=5"
hit "耗材分页"        "GET"  "/haocai/list?ye=1&daXiao=5"
hit "低库存"          "GET"  "/haocai/list?diKuCun=true"
hit "耗材流水"        "GET"  "/haocai/liushui?ye=1&daXiao=5"
hit "配置分页"        "GET"  "/peizhi/list?ye=1&daXiao=5"
hit "首页概览"        "GET"  "/shouye/gaikuang"
hit "营收汇总"        "GET"  "/yingshou/summary"
hit "门店营收"        "GET"  "/yingshou/mendian"
hit "分类营收"        "GET"  "/yingshou/xiangmu"
hit "发型师业绩"      "GET"  "/yingshou/faxingshi"
hit "日趋势"          "GET"  "/yingshou/trend"

# 写操作
hit "新增门店"        "POST" "/mendian/add" '{"menDianMing":"测试门店","diZhi":"测试地址","dianHua":"0592-00000000","dianZhang":"测试店长","yingYeShiJian":"09:00-21:00","gongWeiShu":4}'
hit "新增发型师"      "POST" "/faxingshi/add" '{"gongHao":"FX999","xingMing":"测试员","dianHua":"13900099999","zhiJi":"初级","shanChang":"剪发","menDianId":1,"tiCheng":8.5,"zhuangTai":"在职"}'
hit "充值"           "POST" "/huiyuan/chongzhi" '{"huiYuanId":1,"jinE":500,"zengSongJinE":0,"zhiFuFangShi":"微信","caoZuoRen":"测试"}'
hit "入库"           "POST" "/haocai/ruku" '{"haoCaiId":1,"shuLiang":5,"caoZuoRen":"测试","beiZhu":"冒烟测试入库"}'
hit "新增配置"        "POST" "/peizhi/add" '{"peiZhiJian":"test_key","peiZhiMing":"测试配置","peiZhiZhi":"1","fenZu":"基础","shuoMing":"冒烟测试"}'

""
Write-Output "通过 $pass 项，失败 $fail 项"
