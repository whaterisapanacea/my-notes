package meijiequan.controller;

import meijiequan.service.YingShouService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/yingshou")
public class YingShouController {

    private final YingShouService fuWu;

    public YingShouController(YingShouService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/summary")
    public Map<String, Object> summary(@RequestParam(required = false) String kaiShi,
                                       @RequestParam(required = false) String jieShu,
                                       @RequestParam(required = false) Integer menDianId) {
        return fuWu.chaXunZongHe(kaiShi, jieShu, menDianId);
    }

    @GetMapping("/mendian")
    public List<Map<String, Object>> mendian(@RequestParam(required = false) String kaiShi,
                                             @RequestParam(required = false) String jieShu,
                                             @RequestParam(required = false) Integer menDianId) {
        return fuWu.chaXunMenDian(kaiShi, jieShu, menDianId);
    }

    @GetMapping("/xiangmu")
    public List<Map<String, Object>> xiangMu(@RequestParam(required = false) String kaiShi,
                                             @RequestParam(required = false) String jieShu,
                                             @RequestParam(required = false) Integer menDianId) {
        return fuWu.chaXunXiangMu(kaiShi, jieShu, menDianId);
    }
    @GetMapping("/faxingshi")
    public List<Map<String, Object>> faXingShi(
            @RequestParam(required = false) String kaiShi,
            @RequestParam(required = false) String jieShu,
            @RequestParam(required = false) Integer menDianId) {
        return fuWu.chaXunFaXingShi(kaiShi, jieShu, menDianId);
    }

    @GetMapping("/trend")
    public List<Map<String, Object>> trend(@RequestParam(required = false) String kaiShi,
                                           @RequestParam(required = false) String jieShu,
                                           @RequestParam(required = false) Integer menDianId) {
        return fuWu.chaXunQuZhou(kaiShi, jieShu, menDianId);
    }

    @GetMapping("/zhifufangshi")
    public List<Map<String, Object>> zhiFuFangShi(
            @RequestParam(required = false) String kaiShi,
            @RequestParam(required = false) String jieShu,
            @RequestParam(required = false) Integer menDianId) {
        return fuWu.chaXunZhiFuFangShi(kaiShi, jieShu, menDianId);
    }
}
