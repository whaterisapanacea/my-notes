package meijiequan.controller;

import static meijiequan.common.DanWeiZhuanHuan.shu;
import static meijiequan.common.DanWeiZhuanHuan.shuZhi;
import static meijiequan.common.DanWeiZhuanHuan.wen;

import meijiequan.model.ChongZhiDan;
import meijiequan.model.HuiYuan;
import meijiequan.service.HuiYuanService;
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
@RequestMapping("/huiyuan")
public class HuiYuanController {

    private final HuiYuanService fuWu;

    public HuiYuanController(HuiYuanService fuWu) {
        this.fuWu = fuWu;
    }

    @GetMapping("/list")
    public Map<String, Object> list(@RequestParam(required = false) String guanJianZi,
                                    @RequestParam(required = false) String dengJi,
                                    @RequestParam(required = false) Integer menDianId,
                                    @RequestParam(required = false) String zhuangTai,
                                    @RequestParam(defaultValue = "1") int ye,
                                    @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunList(guanJianZi, dengJi, menDianId, zhuangTai, ye, daXiao);
    }

    @GetMapping("/all")
    public List<Map<String, Object>> all(@RequestParam(required = false) String zhuangTai) {
        return fuWu.chaXunQuanBu(zhuangTai);
    }

    @GetMapping("/detail")
    public HuiYuan detail(@RequestParam int id) {
        return fuWu.chaXunById(id);
    }

    @PostMapping("/add")
    public Map<String, Object> add(@RequestBody HuiYuan h) {
        return fuWu.tianJia(h);
    }

    @PutMapping("/update")
    public Map<String, Object> update(@RequestBody HuiYuan h) {
        return fuWu.xiuGai(h);
    }

    @DeleteMapping("/delete")
    public Map<String, Object> delete(@RequestParam int id) {
        return fuWu.shanChu(id);
    }

    @PostMapping("/dongjie")
    public Map<String, Object> dongJie(@RequestBody Map<String, Object> dan) {
        return fuWu.dongJie(shu(shuZhi(dan, "id")), wen(dan, "zhuangTai"));
    }

    @PostMapping("/chongzhi")
    public Map<String, Object> chongZhi(@RequestBody ChongZhiDan dan) {
        return fuWu.chongZhi(dan);
    }

    @GetMapping("/chongzhi/list")
    public Map<String, Object> chongZhiJiLu(@RequestParam int huiYuanId,
                                            @RequestParam(defaultValue = "1") int ye,
                                            @RequestParam(defaultValue = "10") int daXiao) {
        return fuWu.chaXunChongZhiJiLu(huiYuanId, ye, daXiao);
    }

    @GetMapping("/xiaofei/list")
    public List<?> xiaoFeiLiuShui(@RequestParam int huiYuanId) {
        return fuWu.chaXunXiaoFeiLiuShui(huiYuanId);
    }
}
