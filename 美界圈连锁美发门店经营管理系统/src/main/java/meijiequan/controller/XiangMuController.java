package meijiequan.controller;

import static meijiequan.common.DanWeiZhuanHuan.shu;
import static meijiequan.common.DanWeiZhuanHuan.shuZhi;
import static meijiequan.common.DanWeiZhuanHuan.wen;

import meijiequan.model.XiangMu;
import meijiequan.service.XiangMuService;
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
@RequestMapping("/xiangmu")
public class XiangMuController {

    private final XiangMuService fuWu;

    public XiangMuController(XiangMuService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public Map<String, Object> list(@RequestParam(required = false) String guanJianZi,
                                    @RequestParam(required = false) String fenLei,
                                    @RequestParam(required = false) String zhuangTai,
                                    @RequestParam(defaultValue = "1") int ye,
                                    @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunList(guanJianZi, fenLei, zhuangTai, ye, daXiao);
    }

    @GetMapping("/all")
    public List<Map<String, Object>> all(@RequestParam(required = false) String zhuangTai) {
        return fuWu.chaXunQuanBu(zhuangTai);
    }

    @GetMapping("/shangjia")
    public List<Map<String, Object>> shangJia() {
        return fuWu.chaXunShangJia();
    }

    @GetMapping("/fenlei")
    public List<String> fenLei() {
        return fuWu.chaXunFenLei();
    }

    @GetMapping("/detail")
    public XiangMu detail(@RequestParam int id) {
        return fuWu.chaXunById(id);
    }

    @PostMapping("/add")
    public Map<String, Object> add(@RequestBody XiangMu x) {
        return fuWu.tianJia(x);
    }

    @PutMapping("/update")
    public Map<String, Object> update(@RequestBody XiangMu x) {
        return fuWu.xiuGai(x);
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
