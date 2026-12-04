package meijiequan.launcher;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.URL;
import java.util.Optional;
import java.util.Properties;

/**
 * 启动前的自检与收尾。
 *
 * 这个类是为交付可执行程序而写的分发辅助，不属于登记软件的业务功能，
 * 已在项目根 .copyrightignore 中整体排除，不计入源程序量。
 */
public class QiDongZiJian {

    // 页面特征串，用来判断端口上是不是本程序
    private static final String TE_ZHENG = "美界圈连锁美发门店经营管理系统";

    private static boolean kaiQiZiDong = true;

    private static boolean kaiQiDaKaiLiuLanQi = true;

    // 最终选中的端口，从默认端口一路往后找
    private static String kaiHouDuanKou = "8080";

    public static void sheZhiKaiQiZiDong(boolean kai) {
        kaiQiZiDong = kai;
    }

    public static void sheZhiKaiQiDaKaiLiuLanQi(boolean kai) {
        kaiQiDaKaiLiuLanQi = kai;
    }

    /**
     * 读一下 config.properties 里的开关。
     */
    public static void duShuKaiGuan() {
        String ziJian = caiQu("launch.selfcheck", "yes");
        if ("no".equalsIgnoreCase(ziJian) || "false".equalsIgnoreCase(ziJian)) {
            kaiQiZiDong = false;
        }
        String liuLanQi = caiQu("launch.browser", "yes");
        if ("no".equalsIgnoreCase(liuLanQi) || "false".equalsIgnoreCase(liuLanQi)) {
            kaiQiDaKaiLiuLanQi = false;
        }
    }

    /**
     * 端口优先取命令行参数里的 --server.port=X，其次 config.properties，
     * 再读 classpath 的 application.properties，最后用默认值。
     * 端口要同步给 Spring Boot，不然引导查的是一个端口，服务起在另一个端口上。
     */
    public static void tongBuFuWuDuanKou(String[] args) {
        String duanKou = "";
        for (String kuai : args) {
            if (kuai.startsWith("--server.port=")) {
                duanKou = kuai.substring("--server.port=".length()).trim();
                break;
            }
        }
        if (duanKou.isEmpty()) {
            duanKou = caiQu("server.port", "");
        }
        if (!duanKou.isEmpty()) {
            kaiHouDuanKou = duanKou;
            System.setProperty("server.port", duanKou);
        }
    }

    /**
     * SQLite 数据文件跟着程序走，目录不存在就先建一个，
     * 不然第一次启动时连接会失败。
     */
    public static void chuangJianShuJuMu() {
        if (!kaiQiZiDong) {
            return;
        }
        File shuJuMu = new File("data");
        if (!shuJuMu.exists() && !shuJuMu.mkdirs()) {
            zhuanShe("数据目录 data 建不出来，程序退出。\n"
                    + "请确认程序所在目录可以写入。");
            System.exit(1);
        }
        File kaiHao = new File(shuJuMu, "app.db");
        try {
            if (kaiHao.createNewFile()) {
                // 空库建好了，建表和灌数据交给 Spring Boot 启动时做
                return;
            }
        } catch (Exception e) {
            zhuanShe("数据文件 data/app.db 建不出来："
                    + (e.getMessage() == null ? e.toString() : e.getMessage()));
            System.exit(1);
        }
    }

    /**
     * 启动前把端口理顺：端口被本项目残留进程占着就先清掉，
     * 清不掉或占着的是别的程序就往后换一个端口，
     * 保证程序一定能起来，客户机器上不用改任何配置。
     */
    public static boolean qianZhiChuKouBeiQiangZhan() {
        if (!kaiQiZiDong) {
            return true;
        }
        chuangJianShuJuMu();
        // 从配置的端口开始找，配置没给就从 8080 开始
        int kaiShi = 8080;
        try {
            kaiShi = Integer.parseInt(kaiHouDuanKou);
        } catch (Exception e) {
            // 配置端口不是数字，就从 8080 开始
        }
        for (int i = 0; i < 100; i++) {
            String port = String.valueOf(kaiShi + i);
            if (chongQingDuanKou(port)) {
                kaiHouDuanKou = port;
                System.setProperty("server.port", port);
                return false;
            }
            // 被占着，先试试清掉本项目残留的进程
            if (huaChuBenXiangMuDaiYuCenJingCeng(port) && chongQingDuanKou(port)) {
                kaiHouDuanKou = port;
                System.setProperty("server.port", port);
                return false;
            }
            // 清不掉或者占着的是别的程序，往后换一个端口
        }
        zhuanShe("8080 到 8180 的端口都被占用了，程序退出。\n"
                + "请先关掉占用这些端口的程序，或修改 config.properties 里的 server.port。");
        System.exit(1);
        return true;
    }

    /**
     * 端口空不空：能绑上就是空。
     */
    private static boolean chongQingDuanKou(String port) {
        ServerSocket ss = null;
        try {
            ss = new ServerSocket();
            ss.bind(new InetSocketAddress(Integer.parseInt(port)));
            return true;
        } catch (Exception e) {
            return false;
        } finally {
            if (ss != null) {
                try {
                    ss.close();
                } catch (Exception e) {
                    // 关不上就算了
                }
            }
        }
    }

    /**
     * 清掉占用这个端口的本项目残留进程。
     * 只动命令行里带 meijiequan-1.0.jar 的本项目残留进程，别的程序的端口不碰，
     * 占着的是别人的就返回 false，让上层换端口。
     */
    private static boolean huaChuBenXiangMuDaiYuCenJingCeng(String port) {
        String pid = paChuDuanKouDeJingCeng(port);
        if (pid == null) {
            return false;
        }
        Optional<ProcessHandle> handle = ProcessHandle.of(Long.parseLong(pid));
        if (!handle.isPresent()) {
            return false;
        }
        // 只清本项目自己的残留进程，别的项目的 java 一律不碰
        String mingLing = handle.get().info().commandLine().orElse("");
        if (!mingLing.toLowerCase().contains("meijiequan-1.0.jar")) {
            return false;
        }
        try {
            ProcessBuilder qingChu = new ProcessBuilder("taskkill", "/PID", pid, "/F");
            qingChu.start().waitFor();
            Thread.sleep(500);
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * 从 netstat 输出里找占用这个端口的进程号。
     */
    private static String paChuDuanKouDeJingCeng(String port) {
        try {
            ProcessBuilder pb = new ProcessBuilder("netstat", "-ano");
            pb.redirectErrorStream(true);
            Process p = pb.start();
            BufferedReader du = new BufferedReader(
                    new InputStreamReader(p.getInputStream()));
            String xing;
            while ((xing = du.readLine()) != null) {
                if (!xing.contains("LISTENING")) {
                    continue;
                }
                if (!xing.contains(":" + port + " ")) {
                    continue;
                }
                String[] kuah = xing.trim().split("\\s+");
                if (kuah.length > 0 && kuah[kuah.length - 1].matches("\\d+")) {
                    du.close();
                    p.waitFor();
                    return kuah[kuah.length - 1];
                }
            }
            du.close();
            p.waitFor();
        } catch (Exception e) {
            // 读不到就当清不了
        }
        return null;
    }

    /**
     * 服务起来之后再打开浏览器，用最终选中的端口。
     */
    public static void dengDaiFuWuQiHouDaKaiLiuLanQi() {
        if (!kaiQiDaKaiLiuLanQi) {
            return;
        }
        String duanKou = kaiHouDuanKou;
        for (int i = 0; i < 60; i++) {
            String neiRong = wuFaZiDuan("http://localhost:" + duanKou + "/");
            if (neiRong != null && neiRong.contains(TE_ZHENG)) {
                daKaiLiuLanQi(duanKou);
                return;
            }
            try {
                Thread.sleep(500);
            } catch (InterruptedException e) {
                return;
            }
        }
    }

    /**
     * Windows 上用 rundll32 打开浏览器。Spring Boot 会把 java.awt.headless 设成 true，
     * Desktop.browse() 到这时候已经不能用了。
     */
    private static void daKaiLiuLanQi(String duanKou) {
        String url = "http://localhost:" + duanKou + "/";
        try {
            if (System.getProperty("os.name").toLowerCase().contains("win")) {
                new ProcessBuilder("rundll32", "url.dll,FileProtocolHandler", url).start();
            } else {
                new ProcessBuilder("xdg-open", url).start();
            }
        } catch (Exception e) {
            zhuanShe("浏览器没能自动打开，手动访问 " + url + " 即可。");
        }
    }

    private static String wuFaZiDuan(String url) {
        try {
            URL u = new URL(url);
            HttpURLConnection lian = (HttpURLConnection) u.openConnection();
            lian.setConnectTimeout(2000);
            lian.setReadTimeout(2000);
            BufferedReader du = new BufferedReader(
                    new InputStreamReader(lian.getInputStream(), "UTF-8"));
            StringBuilder sb = new StringBuilder();
            String xing = du.readLine();
            int shu = 0;
            while (xing != null && shu < 200) {
                sb.append(xing);
                xing = du.readLine();
                shu = shu + 1;
            }
            du.close();
            return sb.toString();
        } catch (Exception e) {
            return null;
        }
    }

    /**
     * 配置项优先读 JVM 参数，其次读同目录的 config.properties，
     * 再读 classpath 里的 application.properties，最后用默认值。
     */
    private static String caiQu(String ming, String moRen) {
        String zhi = duXiangZhi(ming);
        if (zhi != null) {
            return zhi;
        }
        if ("server.port".equals(ming)) {
            zhi = duXiangZhi("server.port");
            if (zhi != null) {
                return zhi;
            }
        }
        return moRen;
    }

    private static String duXiangZhi(String ming) {
        String canShu = System.getProperty(ming);
        if (canShu != null && !canShu.trim().isEmpty()) {
            return canShu.trim();
        }
        try {
            File wenJian = new File(System.getProperty("user.dir"), "config.properties");
            if (wenJian.exists()) {
                Properties p = new Properties();
                InputStream in = new FileInputStream(wenJian);
                p.load(in);
                in.close();
                String zhi = p.getProperty(ming);
                if (zhi != null && !zhi.trim().isEmpty()) {
                    return zhi.trim();
                }
            }
        } catch (Exception e) {
            // 读不到就往下走
        }
        try {
            InputStream in = QiDongZiJian.class.getResourceAsStream("/application.properties");
            if (in != null) {
                Properties p = new Properties();
                p.load(in);
                in.close();
                String zhi = p.getProperty(ming);
                if (zhi != null && !zhi.trim().isEmpty()) {
                    return zhi.trim();
                }
            }
        } catch (Exception e) {
            // 读不到就用默认值
        }
        return null;
    }

    public static String getMingCheng() {
        return TE_ZHENG;
    }

    private static void zhuanShe(String xinXi) {
        System.out.println(xinXi);
        System.out.flush();
    }
}
