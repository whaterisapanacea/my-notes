package meijiequan.controller;

import static meijiequan.common.DanWeiZhuanHuan.shu;
import static meijiequan.common.DanWeiZhuanHuan.shuZhi;
import static meijiequan.common.DanWeiZhuanHuan.wen;

import meijiequan.model.HaoCai;
import meijiequan.service.HaoCaiService;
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
@RequestMapping("/haocai")
public class HaoCaiController {

    private final HaoCaiService fuWu;

    public HaoCaiController(HaoCaiService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public Map<String, Object> list(@RequestParam(required = false) String guanJianZi,
                                    @RequestParam(required = false) String fenLei,
                                    @RequestParam(required = false) Integer menDianId,
                                    @RequestParam(required = false) String zhuangTai,
                                    @RequestParam(defaultValue = "false") boolean diKuCun,
                                    @RequestParam(defaultValue = "1") int ye,
                                    @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunList(guanJianZi, fenLei, menDianId, zhuangTai, diKuCun, ye, daXiao);
    }

    @GetMapping("/all")
    public List<Map<String, Object>> all(@RequestParam(required = false) Integer menDianId,
                                         @RequestParam(required = false) String zhuangTai) {
        return fuWu.chaXunQuanBu(menDianId, zhuangTai);
    }

    @GetMapping("/fenlei")
    public List<String> fenLei() {
        return fuWu.chaXunFenLei();
    }

    @GetMapping("/detail")
    public HaoCai detail(@RequestParam int id) {
        return fuWu.chaXunById(id);
    }

    @PostMapping("/add")
    public Map<String, Object> add(@RequestBody HaoCai h) {
        return fuWu.tianJia(h);
    }

    @PutMapping("/update")
    public Map<String, Object> update(@RequestBody HaoCai h) {
        return fuWu.xiuGai(h);
    }

    @DeleteMapping("/delete")
    public Map<String, Object> delete(@RequestParam int id) {
        return fuWu.shanChu(id);
    }

    @PostMapping("/ruku")
    public Map<String, Object> ruKu(@RequestBody Map<String, Object> dan) {
        return fuWu.ruKu(shu(shuZhi(dan, "haoCaiId")), shuZhi(dan, "shuLiang"),
                wen(dan, "caoZuoRen"), wen(dan, "beiZhu"));
    }

    @PostMapping("/chuku")
    public Map<String, Object> chuKu(@RequestBody Map<String, Object> dan) {
        return fuWu.chuKu(shu(shuZhi(dan, "haoCaiId")), shuZhi(dan, "shuLiang"),
                wen(dan, "caoZuoRen"), wen(dan, "beiZhu"), wen(dan, "gongDanHao"));
    }

    @GetMapping("/liushui")
    public Map<String, Object> liuShui(@RequestParam(required = false) Integer haoCaiId,
                                       @RequestParam(defaultValue = "1") int ye,
                                       @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunLiuShui(haoCaiId, ye, daXiao);
    }
}
