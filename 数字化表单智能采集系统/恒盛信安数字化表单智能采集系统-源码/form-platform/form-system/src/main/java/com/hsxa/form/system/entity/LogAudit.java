package com.hsxa.form.system.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("log_audit")
/**
 * LogAudit —— 对应数据库里的一张表，字段跟表里的列一个一个对着来的。表名和列名都在注解里写着，别手贱去改，不然 MyBatis 直接找不到（别问我怎么知道的）。
 */
public class LogAudit {

    @TableId(type = IdType.AUTO)
    private Long id;
    private String traceId;
    private Long userId;
    private String userName;
    private String action;
    private String resourceType;
    private String resourceId;
    private String detail;
    private String ip;
    private String userAgent;
    private String result;
    private Integer costMs;
    private LocalDateTime createTime;
}
