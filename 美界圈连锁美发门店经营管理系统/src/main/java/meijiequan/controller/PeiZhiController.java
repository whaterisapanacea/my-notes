package meijiequan.controller;

import meijiequan.model.XiTongPeiZhi;
import meijiequan.service.PeiZhiService;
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
@RequestMapping("/peizhi")
public class PeiZhiController {

    private final PeiZhiService fuWu;

    public PeiZhiController(PeiZhiService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public Map<String, Object> list(@RequestParam(required = false) String fenZu,
                                    @RequestParam(required = false) String guanJianZi,
                                    @RequestParam(defaultValue = "1") int ye,
                                    @RequestParam(defaultValue = "20") int daXiao) {
        return fuWu.chaXunList(fenZu, guanJianZi, ye, daXiao);
    }

    @GetMapping("/all")
    public List<XiTongPeiZhi> all() {
        return fuWu.chaXunQuanBu();
    }

    @GetMapping("/fenlei")
    public List<String> fenLei() {
        return fuWu.chaXunFenZu();
    }

    @GetMapping("/detail")
    public XiTongPeiZhi detail(@RequestParam int id) {
        return fuWu.chaXunById(id);
    }

    @GetMapping("/zhi")
    public String zhi(@RequestParam String peiZhiJian) {
        return fuWu.chaXianPeiZhiZhi(peiZhiJian);
    }

    @PostMapping("/add")
    public Map<String, Object> add(@RequestBody XiTongPeiZhi p) {
        return fuWu.tianJia(p);
    }

    @PutMapping("/update")
    public Map<String, Object> update(@RequestBody XiTongPeiZhi p) {
        return fuWu.xiuGai(p);
    }

    @DeleteMapping("/delete")
    public Map<String, Object> delete(@RequestParam int id) {
        return fuWu.shanChu(id);
    }
}
