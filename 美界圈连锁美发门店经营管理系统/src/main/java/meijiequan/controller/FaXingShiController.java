package meijiequan.controller;

import meijiequan.model.FaXingShi;
import meijiequan.service.FaXingShiService;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/faxingshi")
public class FaXingShiController {

    private final FaXingShiService fuWu;

    public FaXingShiController(FaXingShiService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public Map<String, Object> list(@RequestParam(required = false) String guanJianZi,
                                    @RequestParam(required = false) Integer menDianId,
                                    @RequestParam(required = false) String zhiJi,
                                    @RequestParam(required = false) String zhuangTai,
                                    @RequestParam(defaultValue = "1") int ye,
                                    @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunList(guanJianZi, menDianId, zhiJi, zhuangTai, ye, daXiao);
    }

    @GetMapping("/all")
    public List<Map<String, Object>> all(@RequestParam(required = false) Integer menDianId,
                                         @RequestParam(required = false) String zhuangTai) {
        return fuWu.chaXunQuanBu(menDianId, zhuangTai);
    }

    @GetMapping("/detail")
    public FaXingShi detail(@RequestParam int id) {
        return fuWu.chaXunById(id);
    }

    @GetMapping("/moRenTiCheng")
    public BigDecimal moRenTiCheng(@RequestParam String zhiJi) {
        return fuWu.chaXunMoRenTiCheng(zhiJi);
    }

    @PostMapping("/add")
    public Map<String, Object> add(@RequestBody FaXingShi x) {
        return fuWu.tianJia(x);
    }

    @PutMapping("/update")
    public Map<String, Object> update(@RequestBody FaXingShi x) {
        return fuWu.xiuGai(x);
    }

    @DeleteMapping("/delete")
    public Map<String, Object> delete(@RequestParam int id) {
        return fuWu.shanChu(id);
    }
}
