package com.hsxa.form.api.web;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

/**
 * 前端用 history 路由，直接访问 /forms/1/data 这种地址时后端得把 index.html 吐回去，
 * 不然刷新一下就 404。只放行前端自己的路由前缀，/api 和 /ai 不在这里拦。
 */
@Controller
public class SpaForwardController {

    @GetMapping({
            "/",
            "/login",
            "/forms",
            "/forms/{id}",
            "/forms/{id}/designer",
            "/forms/{id}/data",
            "/forms/{id}/stats",
            "/forms/{id}/ai",
            "/fill/{code}",
            "/s/{token}"
    })
    public String qianDuanLuYou() {
        // forward 到 classpath 下的 index.html，交给前端路由接着处理
        return "forward:/index.html";
    }
}
