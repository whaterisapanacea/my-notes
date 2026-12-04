package meijiequan.controller;

import static meijiequan.common.DanWeiZhuanHuan.shu;
import static meijiequan.common.DanWeiZhuanHuan.shuZhi;
import static meijiequan.common.DanWeiZhuanHuan.wen;

import meijiequan.model.YuYue;
import meijiequan.service.YuYueService;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/yuyue")
public class YuYueController {

    private final YuYueService fuWu;

    public YuYueController(YuYueService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public Map<String, Object> list(@RequestParam(required = false) String kaiShi,
                                    @RequestParam(required = false) String jieShu,
                                    @RequestParam(required = false) Integer menDianId,
                                    @RequestParam(required = false) Integer faXingShiId,
                                    @RequestParam(required = false) String zhuangTai,
                                    @RequestParam(required = false) String guanJianZi,
                                    @RequestParam(defaultValue = "1") int ye,
                                    @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunList(kaiShi, jieShu, menDianId, faXingShiId, zhuangTai,
                guanJianZi, ye, daXiao);
    }

    @GetMapping("/detail")
    public YuYue detail(@RequestParam int id) {
        return fuWu.chaXunById(id);
    }

    @PostMapping("/add")
    public Map<String, Object> add(@RequestBody YuYue y) {
        return fuWu.tianJia(y);
    }

    @PutMapping("/update")
    public Map<String, Object> update(@RequestBody YuYue y) {
        return fuWu.xiuGai(y);
    }

    @DeleteMapping("/delete")
    public Map<String, Object> delete(@RequestParam int id) {
        return fuWu.shanChu(id);
    }

    @PostMapping("/status")
    public Map<String, Object> status(@RequestBody Map<String, Object> dan) {
        return fuWu.gaiZhuangTai(shu(shuZhi(dan, "id")), wen(dan, "zhuangTai"));
    }
}
