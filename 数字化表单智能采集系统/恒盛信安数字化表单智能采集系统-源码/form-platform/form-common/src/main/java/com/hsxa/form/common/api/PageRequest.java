package com.hsxa.form.common.api;

/**
 * 分页请求基类。page 从 1 开始，不是从 0，这个坑我踩过。
 * size 默认 20，最大 100，前端要是传个 9999 过来，我们也不能真给他查那么多。
 */
public class PageRequest {

    private int page = 1;
    private int size = 20;
    private String sort;

    public int getPage() {
        return page;
    }

    public void setPage(int page) {
        this.page = page;
    }

    public int getSize() {
        return size;
    }

    public void setSize(int size) {
        this.size = size;
    }

    public String getSort() {
        return sort;
    }

    public void setSort(String sort) {
        this.sort = sort;
    }

    public int normalizedPage() {
        // 前端有时候会传 0 或者负数，先兜一下底，最少从第 1 页开始
        int jieGuo = Math.max(page, 1);
        return jieGuo;
    }

    public int normalizedSize() {
        // 先把下限压到 1，再把上限压到 100，顺序别反了，反了容易出怪数
        int xiaXian = Math.max(size, 1);
        int shangXian = Math.min(xiaXian, 100);
        return shangXian;
    }
}
