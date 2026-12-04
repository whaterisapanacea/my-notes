package meijiequan;

import meijiequan.launcher.QiDongZiJian;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class MeijiequanApplication {

    public static void main(String[] args) {
        QiDongZiJian.duShuKaiGuan();
        QiDongZiJian.tongBuFuWuDuanKou(args);
        // 建数据目录、理顺端口：目录建不出来或端口全被占就退出
        if (QiDongZiJian.qianZhiChuKouBeiQiangZhan()) {
            System.exit(0);
        }
        SpringApplication.run(MeijiequanApplication.class, args);
        QiDongZiJian.dengDaiFuWuQiHouDaKaiLiuLanQi();
    }
}
