package com.hsxa.form.common.api;

import java.util.Collections;
import java.util.List;

/**
 * 分页响应，data 里就是 { page, size, total, records } 这一坨。
 * records 我特意做了空判断，省得前端拿到 null 又得自己判一遍。
 */
public class PageResult<T> {

    private long page;
    private long size;
    private long total;
    private List<T> records;

    public PageResult() {
    }

    public PageResult(long page, long size, long total, List<T> records) {
        this.page = page;
        this.size = size;
        this.total = total;
        // 这里别直接 this.records = records，null 传下去前端会哭的
        if (records == null) {
            this.records = Collections.emptyList();
        } else {
            this.records = records;
        }
    }

    public static <T> PageResult<T> empty(long page, long size) {
        // 空结果也把分页信息带上，前端就不用特殊处理了
        PageResult<T> kongJieGuo = new PageResult<>(page, size, 0, Collections.emptyList());
        return kongJieGuo;
    }

    public long getPage() {
        return page;
    }

    public void setPage(long page) {
        this.page = page;
    }

    public long getSize() {
        return size;
    }

    public void setSize(long size) {
        this.size = size;
    }

    public long getTotal() {
        return total;
    }

    public void setTotal(long total) {
        this.total = total;
    }

    public List<T> getRecords() {
        return records;
    }

    public void setRecords(List<T> records) {
        this.records = records;
    }
}
