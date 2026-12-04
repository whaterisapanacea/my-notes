package meijiequan.controller;

import static meijiequan.common.DanWeiZhuanHuan.shu;
import static meijiequan.common.DanWeiZhuanHuan.shuZhi;
import static meijiequan.common.DanWeiZhuanHuan.wen;

import meijiequan.model.MenDian;
import meijiequan.service.MenDianService;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/mendian")
public class MenDianController {

    private final MenDianService fuWu;

    public MenDianController(MenDianService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public List<MenDian> list() {
        return fuWu.chaXunQuanBu();
    }

    @GetMapping("/jingying")
    public List<MenDian> jingYing() {
        return fuWu.chaXunJingYingZhong();
    }

    @GetMapping("/detail")
    public MenDian detail(@RequestParam int id) {
        return fuWu.chaXunById(id);
    }

    @PostMapping("/add")
    public Map<String, Object> add(@RequestBody MenDian m) {
        return fuWu.tianJia(m);
    }

    @PutMapping("/update")
    public Map<String, Object> update(@RequestBody MenDian m) {
        return fuWu.xiuGai(m);
    }

    @DeleteMapping("/delete")
    public Map<String, Object> delete(@RequestParam int id) {
        return fuWu.shanChu(id);
    }

    @PostMapping("/zhuangtai")
    public Map<String, Object> zhuangTai(@RequestBody Map<String, Object> dan) {
        return fuWu.gaiZhuangTai(shu(shuZhi(dan, "id")), wen(dan, "zhuangTai"));
    }
}
