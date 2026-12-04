package meijiequan.controller;

import static meijiequan.common.DanWeiZhuanHuan.shu;
import static meijiequan.common.DanWeiZhuanHuan.shuZhi;
import static meijiequan.common.DanWeiZhuanHuan.wen;

import meijiequan.model.KaiDanDan;
import meijiequan.service.KaiDanService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/kaidan")
public class KaiDanController {

    private final KaiDanService fuWu;

    public KaiDanController(KaiDanService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public Map<String, Object> list(@RequestParam(required = false) String kaiShi,
                                    @RequestParam(required = false) String jieShu,
                                    @RequestParam(required = false) Integer menDianId,
                                    @RequestParam(required = false) Integer faXingShiId,
                                    @RequestParam(required = false) String zhiFuFangShi,
                                    @RequestParam(required = false) String zhuangTai,
                                    @RequestParam(required = false) String guanJianZi,
                                    @RequestParam(defaultValue = "1") int ye,
                                    @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunList(kaiShi, jieShu, menDianId, faXingShiId, zhiFuFangShi,
                zhuangTai, guanJianZi, ye, daXiao);
    }

    @GetMapping("/detail")
    public Map<String, Object> detail(@RequestParam int id) {
        return fuWu.chaXunDetail(id);
    }

    @PostMapping("/suanjie")
    public Map<String, Object> suanJie(@RequestBody KaiDanDan dan) {
        return fuWu.suanJie(dan);
    }

    @PostMapping("/add")
    public Map<String, Object> add(@RequestBody KaiDanDan dan) {
        return fuWu.kaiDan(dan);
    }

    @PostMapping("/tuidan")
    public Map<String, Object> tuiDan(@RequestBody Map<String, Object> dan) {
        return fuWu.tuiDan(shu(shuZhi(dan, "gongDanId")), wen(dan, "liYou"));
    }
}
