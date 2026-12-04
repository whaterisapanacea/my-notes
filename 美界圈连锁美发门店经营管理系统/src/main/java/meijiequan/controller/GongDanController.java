package meijiequan.controller;

import meijiequan.model.PingJiaDan;
import meijiequan.service.GongDanService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/gongdan")
public class GongDanController {

    private final GongDanService fuWu;

    public GongDanController(GongDanService fuWu) {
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

    @PostMapping("/pingjia")
    public Map<String, Object> pingJia(@RequestBody PingJiaDan dan) {
        return fuWu.pingJia(dan);
    }
}
