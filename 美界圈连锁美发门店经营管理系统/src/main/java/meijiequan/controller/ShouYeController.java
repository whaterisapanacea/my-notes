package meijiequan.controller;

import meijiequan.service.ShouYeService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/shouye")
public class ShouYeController {

    private final ShouYeService fuWu;

    public ShouYeController(ShouYeService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/gaikuang")
    public Map<String, Object> gaiKuang() {
        return fuWu.gaiKuang();
    }

    @GetMapping("/zuijin")
    public List<Map<String, Object>> zuiJinKaiDan(@RequestParam(defaultValue = "8") int shuLiang) {
        return fuWu.zuiJinKaiDan(shuLiang);
    }
}
