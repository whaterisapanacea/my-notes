package com.hsxa.form.api;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableAsync;

import java.io.File;

/**
 * 恒盛信安数字化表单智能采集系统 API 启动类。
 */
@EnableAsync
@MapperScan("com.hsxa.form.**.mapper")
@SpringBootApplication(scanBasePackages = "com.hsxa.form")
/**
 * FormPlatformApplication —— 这个类平时不太改，放这儿备着。有啥说的我写在下面了。
 */
public class FormPlatformApplication {

    public static void main(String[] args) {
        // 数据目录解析顺序：
        // 1. 环境变量 DATA_DIR（部署时显式指定）
        // 2. 打包版：从 classpath 里反推出 exe 所在目录，双击运行时数据放 exe 同级的 data，
        //    不再依赖"当前目录"——双击或快捷方式启动时当前目录不可控，
        //    拿相对路径 ./data 建库会建到别处去，启动直接失败
        // 3. 开发模式（java -jar，相对路径 classpath）：回退 ./data，靠工作目录
        String shuJuMuLu = System.getenv("DATA_DIR");
        if (shuJuMuLu == null || shuJuMuLu.isBlank()) {
            String classPath = System.getProperty("java.class.path", "");
            // jpackage 启动时 classpath 是绝对路径（形如 D:/.../app/form-platform.jar），
            // 开发模式 java -jar 传的是相对路径，两者靠这个区分
            boolean shiDaoPingTai = classPath.matches("(?i)^[A-Za-z]:.*form-platform\\.jar")
                    || classPath.startsWith("/");
            if (shiDaoPingTai) {
                int jarIdx = classPath.indexOf("form-platform.jar");
                String jarQianZhui = classPath.substring(0, jarIdx).replace("\"", "");
                File jarMuLu = new File(jarQianZhui).getParentFile();
                // jpackage 结构：<程序目录>/app/form-platform.jar，data 要放 <程序目录>/data
                File exeMuLu = jarMuLu != null ? jarMuLu.getParentFile() : null;
                if (exeMuLu != null && exeMuLu.exists()) {
                    shuJuMuLu = new File(exeMuLu, "data").getAbsolutePath();
                }
            }
        }
        if (shuJuMuLu == null || shuJuMuLu.isBlank()) {
            shuJuMuLu = "./data";
        }

        // SQLite 不会自己建目录，数据文件放 <数据目录>/app.db
        new File(shuJuMuLu).mkdirs();
        // 附件目录一并建好，省得上传时再判断
        new File(shuJuMuLu + "/uploads").mkdirs();

        // 关键一步：把解析出的目录注入 Spring 配置。
        // application.yml 里写的是 ${DATA_DIR:./data}，不设这个属性它永远按
        // 当前目录解析 ./data，双击启动时当前目录不可控，建库直接失败
        System.setProperty("DATA_DIR", shuJuMuLu);

        SpringApplication.run(FormPlatformApplication.class, args);
    }
}
