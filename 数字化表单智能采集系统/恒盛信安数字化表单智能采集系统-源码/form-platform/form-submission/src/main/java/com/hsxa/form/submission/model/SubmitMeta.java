package com.hsxa.form.submission.model;

import lombok.Data;

import java.time.LocalDateTime;

@Data
/**
 * SubmitMeta —— 接口进出用的一个对象，字段就是 JSON 里那几个 key。前端照着这个取数据，名字别乱改，不然页面上一片空白。
 */
public class SubmitMeta {

    private LocalDateTime startedAt;
    private Integer durationMs;
    private String channel;
    private String deviceId;
    private String source;
}
