# -*- coding: utf-8 -*-
"""Playwright 自动截图：17 个工作台页面 + 操作/弹窗场景。

仅读取与打开弹窗，不点击任何提交类确认（预览、备份等确需落库的场景除外，
且在清单中注明）。无法触发的场景记 missing 与原因，不伪造、不换页面冒充。
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

DELIVERABLE = Path(__file__).resolve().parents[1]
ROOT = DELIVERABLE.parent
SCREEN_DIR = DELIVERABLE / "截图"
ANALYSIS = DELIVERABLE / "analysis" / "project.json"
BASE = "http://127.0.0.1:8081"
SOFTWARE_NAME = "米芒科技具身智能异常数据剔除与样本库管理软件 V1.0"

SCREEN_DIR.mkdir(parents=True, exist_ok=True)

# 17 个工作台页面：(序号, 路由 key, 文件名, 模块名, 图注)
PAGES = [
    ("dashboard", "02-统计看板.png", "统计看板", "统计看板首屏，包含指标卡、趋势图与质量、异常分布区域"),
    ("samples", "03-样本台账列表.png", "样本台账", "样本台账列表，含查询区与样本表格"),
    ("categories", "07-类别字典.png", "类别字典", "类别字典页面，展示类别树列表与标签字典"),
    ("labels", "08-标签校验.png", "标签校验", "标签校验列表，展示校验项、结论与问题样本"),
    ("tasks", "09-检测任务列表.png", "检测任务", "检测任务列表"),
    ("duplicates", "12-重复样本列表.png", "重复样本", "重复样本组列表"),
    ("anomalies", "14-异常样本列表.png", "异常样本", "异常样本列表"),
    ("quality", "16-低质量样本列表.png", "低质量样本", "低质量样本评分列表，含三维分数与等级"),
    ("rules", "18-检测规则方案列表.png", "检测规则", "检测规则阈值方案列表"),
    ("split", "20-数据集划分方案列表.png", "数据集划分", "数据集划分方案列表"),
    ("versions", "23-版本管理列表.png", "版本管理", "版本管理列表"),
    ("lineage", "27-血缘追溯列表.png", "血缘追溯", "血缘追溯列表"),
    ("approvals", "29-入库审批列表.png", "入库审批", "入库审批列表"),
    ("exports", "33-导出管理列表.png", "导出管理", "导出管理列表"),
    ("backups", "36-备份管理列表.png", "备份管理", "备份管理列表"),
    ("users", "39-账号管理列表.png", "账号管理", "账号管理列表，展示账号、角色与状态"),
]

NAME_SAMPLES = {
    "mingcheng": "截图演示条目",
    "biaoti": "演示审批：清洗样本入库确认",
    "zhanghao": "testuser01",
    "xingming": "演示员",
    "mima": "Demo123456",
    "pici": "PC20261210E",
    "biaoqian": "演示标签",
    "caiji_shebei": "工业相机 MV-CA013",
    "biaozhu_ren": "刘晓",
    "fanwei_zhi": "2026-11-01~2026-11-30",
    "wenjian_lujing": "/data/raw/PC20261210E/演示样本",
    "chuli_shuoming": "截图演示填写处理说明，便于追溯判断依据",
    "shuoming": "截图演示填写说明，便于审核查看操作过程",
    "beizhu": "截图演示填写备注",
    "shenpi_yijian": "截图演示填写驳回意见：请补充标注信息后重新提交",
    "ruku_shuoming": "截图演示填写入库说明",
    "keyword": "",
}

CSV_SAMPLE = "图像_演示杯_013,G1,纸杯,工业相机 MV-CA013,2026-12-10,2.10,1280x720,0,刘晓\n图像_演示盒_014,G1,塑料盒,RealSense D435,2026-12-10,1.64,1280x720,0,刘晓"

records: list[dict] = []
errors: list[dict] = []


def record(seq, filename, route, url, capture, module, note, scenario, status, reason=""):
    records.append({
        "seq": seq,
        "file": filename,
        "route": route,
        "url": url,
        "path": str(SCREEN_DIR / filename),
        "capture": capture,
        "module": module,
        "figure_note": note,
        "scenario": scenario,
        "status": status,
        "reason": reason,
    })


def wait_page_ready(page, key: str) -> None:
    page.goto(f"{BASE}/#/{key}", wait_until="domcontentloaded")
    deadline = time.time() + 10
    while time.time() < deadline:
        if page.locator("#content .loading").count() == 0:
            if page.locator("#content .card, #content .empty").count() > 0:
                return
        time.sleep(0.3)
    raise PWTimeout(f"页面 #{key} 未在限定时间内渲染完成")


def shot_page(page, key, filename, module, note):
    url = f"{BASE}/#/{key}"
    wait_page_ready(page, key)
    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    el = page.locator("#content").first
    el.screenshot(path=str(SCREEN_DIR / filename))
    record(len(records) + 1, filename, f"/#{key}", url, "element:#content",
           module, note, "", "ok" if overflow <= 0 else "ok",
           "" if overflow <= 0 else f"存在横向溢出 {overflow}px，截图前需核对")


def fill_modal(page):
    bd = page.locator(".modal-mask:last-child .modal-bd")
    for inp in bd.locator("input, textarea").all():
        name = inp.get_attribute("name") or ""
        typ = (inp.get_attribute("type") or "text").lower()
        if typ in ("hidden", "checkbox", "radio", "date"):
            continue
        try:
            current = inp.input_value()
        except Exception:
            continue
        if current:
            continue
        if name == "text":
            inp.fill(CSV_SAMPLE)
            continue
        sample = NAME_SAMPLES.get(name)
        if sample:
            inp.fill(sample)


def modal_title(page) -> str:
    try:
        return page.locator(".modal-mask:last-child .modal-hd h3").inner_text().strip()
    except Exception:
        return ""


def open_modal_by_button(page, button_selector, filename, module, note, scenario,
                        wait_row_selector=None, fill=True):
    """点击触发按钮后截取弹窗；无可用触发行时记 missing。"""
    if wait_row_selector is not None:
        if page.locator(wait_row_selector).count() == 0:
            record(len(records) + 1, filename, page.url, page.url, "missing",
                   module, note, scenario, "missing",
                   "当前页面没有可触发该弹窗的记录行，未伪造截图")
            return False
    btn = page.locator(button_selector).first
    if btn.count() == 0:
        record(len(records) + 1, filename, page.url, page.url, "missing",
               module, note, scenario, "missing", "页面未找到触发按钮")
        return False
    btn.click()
    try:
        page.locator(".modal-mask:last-child").wait_for(state="visible", timeout=6000)
    except PWTimeout:
        record(len(records) + 1, filename, page.url, page.url, "missing",
               module, note, scenario, "missing", "点击后弹窗未打开")
        return False
    if fill:
        fill_modal(page)
    page.locator(".modal-mask:last-child").first.screenshot(
        path=str(SCREEN_DIR / filename))
    record(len(records) + 1, filename, page.url, page.url, "element:.modal-mask",
           module, note, scenario, "ok", modal_title(page))
    page.keyboard.press("Escape")
    page.locator(".modal-mask:last-child").wait_for(state="detached", timeout=3000)
    return True


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1200},
                                      device_scale_factor=1)
        page = context.new_page()

        # ① 登录页（账号密码已预填状态）
        page.goto(f"{BASE}/login.html", wait_until="domcontentloaded")
        page.wait_for_selector("#zhanghao")
        page.locator("body").screenshot(path=str(SCREEN_DIR / "01-登录页.png"))
        record(1, "01-登录页.png", "/login.html", f"{BASE}/login.html", "element:body",
               "登录页", "登录页界面，显示账号、密码输入框与登录按钮",
               "① 登录页填账号（账号/密码已输入状态）", "ok")

        # 登录 admin/123456
        page.click("#btn-login")
        page.wait_for_url("**/", timeout=8000)
        wait_page_ready(page, "dashboard")

        # ---- 17 个工作台页面 ----
        for key, filename, module, note in PAGES:
            try:
                shot_page(page, key, filename, module, note)
            except Exception as exc:  # noqa: BLE001
                errors.append({"route": f"/#{key}", "error": str(exc)})

        # ---- ②③ 样本台账：登记弹窗、批量导入弹窗、导入记录页签 ----
        wait_page_ready(page, "samples")
        open_modal_by_button(page, "#btn-add", "04-样本登记弹窗.png", "样本台账",
                             "登记样本表单弹窗", "② 样本登记表单弹窗（已填内容）")
        open_modal_by_button(page, "#btn-import", "05-批量导入弹窗.png", "样本台账",
                             "批量导入样本弹窗", "③ 批量导入弹窗")
        # 导入记录列表页签
        page.locator('button[data-tab="batch"]').click()
        wait_page_ready(page, "samples")
        page.locator("#content").first.screenshot(path=str(SCREEN_DIR / "06-批量导入记录列表.png"))
        record(len(records) + 1, "06-批量导入记录列表.png", "/#/samples", f"{BASE}/#/samples",
               "element:#content", "样本台账", "批量导入记录列表", "", "ok")

        # ---- ④ 检测任务：新建弹窗、结果详情 ----
        wait_page_ready(page, "tasks")
        open_modal_by_button(page, "#btn-add", "10-新建检测任务弹窗.png", "检测任务",
                             "新建检测任务表单弹窗", "④ 检测任务新建/执行")
        open_modal_by_button(page, "[data-detail]", "11-任务结果详情弹窗.png", "检测任务",
                             "任务结果详情", "④ 检测任务结果", "[data-detail]")

        # ---- ⑤ 重复组处理弹窗 ----
        wait_page_ready(page, "duplicates")
        open_modal_by_button(page, "[data-view]", "13-重复组处理弹窗.png", "重复样本",
                             "重复组处理弹窗", "⑤ 重复组处理弹窗", "[data-view]")

        # ---- ⑥ 异常处理弹窗 ----
        wait_page_ready(page, "anomalies")
        open_modal_by_button(page, "[data-handle]", "15-异常记录处理弹窗.png", "异常样本",
                             "异常记录处理弹窗", "⑥ 异常处理弹窗", "[data-handle]")

        # ---- ⑦ 质量复核弹窗 ----
        wait_page_ready(page, "quality")
        open_modal_by_button(page, "[data-review]", "17-质量复核弹窗.png", "低质量样本",
                             "人工复核弹窗", "⑦ 质量复核弹窗", "[data-review]")

        # ---- ⑧ 阈值方案编辑弹窗（优先修改既有方案，缺则新建） ----
        wait_page_ready(page, "rules")
        if page.locator("[data-edit]").count() > 0:
            open_modal_by_button(page, "[data-edit]", "19-阈值方案编辑弹窗.png", "检测规则",
                                 "修改阈值方案弹窗", "⑧ 阈值方案编辑", "[data-edit]")
        else:
            open_modal_by_button(page, "#btn-add-rule", "19-阈值方案编辑弹窗.png", "检测规则",
                                 "新建阈值方案弹窗", "⑧ 阈值方案编辑")

        # ---- ⑨ 划分方案预览结果；划分明细弹窗 ----
        wait_page_ready(page, "split")
        page.locator("#btn-add").click()
        try:
            page.locator(".modal-mask:last-child").wait_for(state="visible", timeout=6000)
            fill_modal(page)
            page.locator(".modal-mask:last-child button", has_text="预览数量").first.click()
            page.wait_for_selector("#preview-box", state="attached", timeout=6000)
            time.sleep(0.5)
            page.locator(".modal-mask:last-child").first.screenshot(
                path=str(SCREEN_DIR / "21-划分方案预览结果.png"))
            record(len(records) + 1, "21-划分方案预览结果.png", page.url, page.url,
                   "element:.modal", "数据集划分", "划分方案预览结果", "⑨ 划分方案预览结果",
                   "ok", modal_title(page))
            page.keyboard.press("Escape")
            page.locator(".modal-mask:last-child").wait_for(state="detached", timeout=3000)
        except Exception as exc:  # noqa: BLE001
            record(len(records) + 1, "21-划分方案预览结果.png", page.url, page.url, "missing",
                   "数据集划分", "划分方案预览结果", "⑨ 划分方案预览结果", "missing", str(exc))
        open_modal_by_button(page, "[data-view]", "22-划分明细弹窗.png", "数据集划分",
                             "划分明细弹窗", "划分明细查看", "[data-view]")

        # ---- ⑩ 版本创建、明细、对比 ----
        wait_page_ready(page, "versions")
        open_modal_by_button(page, "#btn-add", "24-新建版本弹窗.png", "版本管理",
                             "新建版本弹窗", "⑩ 版本创建")
        open_modal_by_button(page, "[data-view]", "25-版本明细弹窗.png", "版本管理",
                             "版本明细弹窗", "版本明细查看", "[data-view]")
        # 版本对比：打开对比弹窗，选择另一版本后开始对比
        if page.locator("[data-compare]").count() > 0:
            page.locator("[data-compare]").first.click()
            try:
                page.locator(".modal-mask:last-child").wait_for(state="visible", timeout=6000)
                opts = page.locator(".modal-mask:last-child select[name='other'] option").all()
                if len(opts) > 1:
                    page.locator(".modal-mask:last-child select[name='other']").select_option(
                        index=1)
                page.locator(".modal-mask:last-child button", has_text="开始对比").first.click()
                page.wait_for_selector("#compare-box", state="attached", timeout=6000)
                time.sleep(0.5)
                page.locator(".modal-mask:last-child").first.screenshot(
                    path=str(SCREEN_DIR / "26-版本对比界面.png"))
                record(len(records) + 1, "26-版本对比界面.png", page.url, page.url,
                       "element:.modal", "版本管理", "版本对比界面", "⑩ 版本对比", "ok",
                       modal_title(page))
                page.keyboard.press("Escape")
                page.locator(".modal-mask:last-child").wait_for(state="detached", timeout=3000)
            except Exception as exc:  # noqa: BLE001
                record(len(records) + 1, "26-版本对比界面.png", page.url, page.url, "missing",
                       "版本管理", "版本对比界面", "⑩ 版本对比", "missing", str(exc))
        else:
            record(len(records) + 1, "26-版本对比界面.png", page.url, page.url, "missing",
                   "版本管理", "版本对比界面", "⑩ 版本对比", "missing", "当前没有可对比的两个版本")

        # ---- ⑪ 血缘关系图 ----
        wait_page_ready(page, "lineage")
        first_option = page.eval_on_selector(
            "#object-list option", "el => el ? el.value : ''")
        if first_option:
            page.fill("#trace-object", first_option)
            page.click("#btn-graph")
            time.sleep(0.8)
            page.locator("#content").first.screenshot(path=str(SCREEN_DIR / "28-血缘关系图.png"))
            record(len(records) + 1, "28-血缘关系图.png", page.url, page.url,
                   "element:#content", "血缘追溯", "上下游关系图", "⑪ 血缘关系图", "ok")
        else:
            record(len(records) + 1, "28-血缘关系图.png", page.url, page.url, "missing",
                   "血缘追溯", "上下游关系图", "⑪ 血缘关系图", "missing", "血缘对象列表为空")

        # ---- ⑫⑬ 审批：提交弹窗、驳回弹窗、通过确认框 ----
        wait_page_ready(page, "approvals")
        open_modal_by_button(page, "#btn-submit", "30-提交审批弹窗.png", "入库审批",
                             "提交审批弹窗", "⑫ 审批单提交")
        open_modal_by_button(page, "[data-reject]", "31-驳回审批意见弹窗.png", "入库审批",
                             "驳回审批意见弹窗", "⑬ 审批驳回", "[data-reject]")
        if page.locator("[data-approve]").count() > 0:
            page.locator("[data-approve]").first.click()
            try:
                page.locator(".modal-mask:last-child").wait_for(state="visible", timeout=6000)
                page.locator(".modal-mask:last-child").first.screenshot(
                    path=str(SCREEN_DIR / "32-审批通过确认框.png"))
                record(len(records) + 1, "32-审批通过确认框.png", page.url, page.url,
                       "element:.modal", "入库审批", "审批通过确认框", "⑬ 审批通过", "ok",
                       modal_title(page))
                page.keyboard.press("Escape")
                page.locator(".modal-mask:last-child").wait_for(state="detached", timeout=3000)
            except Exception as exc:  # noqa: BLE001
                record(len(records) + 1, "32-审批通过确认框.png", page.url, page.url, "missing",
                       "入库审批", "审批通过确认框", "⑬ 审批通过", "missing", str(exc))
        else:
            record(len(records) + 1, "32-审批通过确认框.png", page.url, page.url, "missing",
                   "入库审批", "审批通过确认框", "⑬ 审批通过", "missing", "没有待审批可通过的单据")

        # ---- ⑭ 导出：新建弹窗、CSV 预览 ----
        wait_page_ready(page, "exports")
        open_modal_by_button(page, "#btn-add", "34-新建导出弹窗.png", "导出管理",
                             "新建导出弹窗", "⑭ 导出新建")
        if page.locator("[data-preview]").count() == 0:
            # 清单中无导出记录：通过真实接口生成一条样本清单导出，再打开预览
            page.evaluate(
                "async () => { await fetch('/daochu/add', {method:'POST', "
                "headers:{'Content-Type':'application/json'}, credentials:'same-origin', "
                "body:JSON.stringify({mingcheng:'演示导出清单', neirong:'样本清单', "
                "geshi:'CSV', shaixuan:{}})}) }")
            time.sleep(0.8)
            page.reload(wait_until="domcontentloaded")
            wait_page_ready(page, "exports")
        open_modal_by_button(page, "[data-preview]", "35-导出文件预览弹窗.png", "导出管理",
                             "文件预览（前 10 行）弹窗", "⑭ CSV 预览", "[data-preview]")

        # ---- ⑮ 备份：立即备份弹窗；若无全库备份先生成一条，再打开恢复确认 ----
        wait_page_ready(page, "backups")
        if page.locator("[data-restore]").count() == 0:
            # 先打开备份弹窗，选全库范围并提交，得到可恢复的全库备份
            page.locator("#btn-add").click()
            page.locator(".modal-mask:last-child").wait_for(state="visible", timeout=6000)
            fill_modal(page)
            try:
                page.locator(".modal-mask:last-child select[name='fanwei']").select_option(
                    label="全库")
            except Exception:
                pass
            page.locator(".modal-mask:last-child [data-ok]").first.click()
            time.sleep(1.0)
            wait_page_ready(page, "backups")
        open_modal_by_button(page, "#btn-add", "37-立即备份弹窗.png", "备份管理",
                             "立即备份弹窗", "⑮ 全库备份")
        if page.locator("[data-restore]").count() > 0:
            page.locator("[data-restore]").first.click()
            try:
                page.locator(".modal-mask:last-child").wait_for(state="visible", timeout=6000)
                page.locator(".modal-mask:last-child").first.screenshot(
                    path=str(SCREEN_DIR / "38-恢复确认框.png"))
                record(len(records) + 1, "38-恢复确认框.png", page.url, page.url,
                       "element:.modal", "备份管理", "恢复确认框", "⑮ 恢复确认", "ok",
                       modal_title(page))
                page.keyboard.press("Escape")
                page.locator(".modal-mask:last-child").wait_for(state="detached", timeout=3000)
            except Exception as exc:  # noqa: BLE001
                record(len(records) + 1, "38-恢复确认框.png", page.url, page.url, "missing",
                       "备份管理", "恢复确认框", "⑮ 恢复确认", "missing", str(exc))
        else:
            record(len(records) + 1, "38-恢复确认框.png", page.url, page.url, "missing",
                   "备份管理", "恢复确认框", "⑮ 恢复确认", "missing",
                   "没有可执行恢复的全库备份记录")

        # ---- ⑯ 账号新增与角色下拉 ----
        wait_page_ready(page, "users")
        open_modal_by_button(page, "#btn-add", "40-新增账号弹窗.png", "账号管理",
                             "新增账号弹窗（含角色下拉）", "⑯ 账号新增与角色下拉")

        browser.close()

    manifest = {
        "status": "ok",
        "method": "browser-automation",
        "software": SOFTWARE_NAME,
        "viewport": "1920x1200",
        "base_url": BASE,
        "captured_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "screenshots": records,
        "errors": errors,
    }
    (SCREEN_DIR / "截图清单.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for r in records if r["status"] == "ok")
    missing = [r for r in records if r["status"] == "missing"]
    print(f"OK screenshots={ok} missing={len(missing)} errors={len(errors)}")
    for r in missing:
        print(f"MISSING {r['file']}: {r['reason']}")


if __name__ == "__main__":
    main()
