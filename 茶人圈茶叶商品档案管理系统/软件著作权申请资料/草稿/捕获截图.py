from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import Page, sync_playwright


BASE_URL = "http://127.0.0.1:8080"
MATERIAL_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MATERIAL_ROOT.parent
SHOT_DIR = MATERIAL_ROOT / "截图"
RUN_DIR = MATERIAL_ROOT / "截图运行数据"
IMPORT_FILE = RUN_DIR / "茶叶档案9月新到.csv"
EXPORT_FILE = RUN_DIR / "截图导出结果.csv"

SHOT_DIR.mkdir(parents=True, exist_ok=True)
RUN_DIR.mkdir(parents=True, exist_ok=True)

records: list[dict] = []


def add_record(
    module: str,
    figure: str,
    title: str,
    file_name: str,
    purpose: str,
    capture: str,
    path: Path,
) -> None:
    with Image.open(path) as image:
        width, height = image.size
    records.append(
        {
            "module": module,
            "figure": figure,
            "title": title,
            "path": str(path),
            "relative_path": "截图/" + file_name,
            "purpose": purpose,
            "capture": capture,
            "width": width,
            "height": height,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    )
    print(f"captured {figure} {title}: {width}x{height}")


def save_locator(locator, file_name: str, **meta) -> None:
    path = SHOT_DIR / file_name
    locator.screenshot(path=str(path))
    add_record(path=path, file_name=file_name, **meta)


def wait_list(page: Page) -> None:
    page.locator("#list-loading").wait_for(state="hidden")
    page.wait_for_function(
        "() => document.querySelectorAll('#chaye-tbody tr').length > 0",
        timeout=10_000,
    )
    page.wait_for_timeout(250)


def wait_for_no_toasts(page: Page) -> None:
    page.wait_for_function(
        "() => document.querySelectorAll('#toast-wrap .toast').length === 0",
        timeout=6_000,
    )
    page.wait_for_timeout(100)


def save_container_clean(page: Page, file_name: str, **meta) -> None:
    page.evaluate("document.querySelector('.topbar').style.display = 'none'")
    page.wait_for_timeout(100)
    save_locator(page.locator(".container"), file_name, **meta)
    page.evaluate("document.querySelector('.topbar').style.display = ''")


def save_union(page: Page, selectors: list[str], file_name: str, **meta) -> None:
    boxes = []
    for selector in selectors:
        box = page.locator(selector).bounding_box()
        if box:
            boxes.append(box)
    if not boxes:
        raise RuntimeError("无法取得截图区域：" + "、".join(selectors))
    left = max(0, min(box["x"] for box in boxes) - 6)
    top = max(0, min(box["y"] for box in boxes) - 6)
    right = max(box["x"] + box["width"] for box in boxes) + 6
    bottom = max(box["y"] + box["height"] for box in boxes) + 6
    path = SHOT_DIR / file_name
    page.screenshot(
        path=str(path),
        clip={"x": left, "y": top, "width": right - left, "height": bottom - top},
    )
    add_record(path=path, file_name=file_name, **meta)


def save_container_with_toast(page: Page, file_name: str, **meta) -> None:
    page.evaluate("document.querySelector('.topbar').style.display = 'none'")
    page.wait_for_timeout(100)
    container = page.locator(".container").bounding_box()
    toast = page.locator("#toast-wrap .toast").last.bounding_box()
    if not container or not toast:
        raise RuntimeError("无法取得主内容或提示区域的截图范围")
    left = max(0, min(container["x"], toast["x"]) - 8)
    top = max(0, min(container["y"], toast["y"]) - 8)
    right = min(1440, max(container["x"] + container["width"], toast["x"] + toast["width"]) + 8)
    bottom = min(1300, max(container["y"] + container["height"], toast["y"] + toast["height"]) + 8)
    path = SHOT_DIR / file_name
    page.screenshot(
        path=str(path),
        clip={"x": left, "y": top, "width": right - left, "height": bottom - top},
    )
    page.evaluate("document.querySelector('.topbar').style.display = ''")
    add_record(path=path, file_name=file_name, **meta)


def close_modal(page: Page) -> None:
    modal = page.locator(".modal").last
    if modal.count():
        close_button = modal.locator(".modal-foot button[data-act='close']").last
        if close_button.count():
            close_button.click()
        else:
            modal.locator(".modal-head button[data-act='close']").click()
        modal.wait_for(state="detached")
        page.wait_for_timeout(150)


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(
            viewport={"width": 1440, "height": 1300},
            accept_downloads=True,
            locale="zh-CN",
        )
        page = context.new_page()

        page.goto(BASE_URL + "/login.html", wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        save_locator(
            page.locator(".login-wrap"),
            "01-登录页整体.png",
            module="登录与会话管理",
            figure="图 7-1",
            title="登录页整体",
            purpose="展示登录页品牌区、账号密码、7 天内免登录和登录按钮。",
            capture="element:.login-wrap",
        )

        page.fill("#account", "admin")
        page.fill("#password", "123456")
        page.click("#login-btn")
        page.wait_for_url(BASE_URL + "/")
        wait_list(page)

        initial = page.evaluate(
            """
            async () => {
              const response = await fetch('/chaye/list?page=1&page_size=10');
              return await response.json();
            }
            """
        )
        assert initial["code"] == 0, initial
        assert initial["data"]["total"] == 20, initial["data"]["total"]
        assert initial["data"]["counts"] == {"在售": 19, "已归档": 1}, initial["data"]["counts"]

        body_text = page.locator("body").inner_text()
        for forbidden in ("UI测试", "导入测试"):
            assert forbidden not in body_text, forbidden

        page.click("#user-btn")
        page.locator("#user-menu").wait_for(state="visible")
        save_union(
            page,
            [".user-box", "#user-menu"],
            "02-用户菜单.png",
            module="登录与会话管理",
            figure="图 7-2",
            title="用户菜单",
            purpose="展示当前用户、修改密码、关于系统、关闭服务和退出登录菜单。",
            capture="viewport-clip:user-box+user-menu",
        )
        page.click("#user-btn")

        save_container_clean(
            page,
            "03-档案列表整体.png",
            module="档案检索与列表",
            figure="图 7-3",
            title="档案列表整体",
            purpose="展示检索区、状态页签、档案表格和分页工具栏。",
            capture="element:.container+topbar-hidden",
        )

        page.fill("#q-keyword", "龙井")
        page.locator("#filter-form button[type='submit']").click()
        page.wait_for_function(
            "() => { const box = document.querySelector('#filter-summary'); "
            "return box && !box.classList.contains('hide') && box.textContent.includes('龙井'); }"
        )
        wait_list(page)
        save_container_clean(
            page,
            "04-关键词检索结果.png",
            module="档案检索与列表",
            figure="图 7-4",
            title="关键词检索结果",
            purpose="展示关键词“龙井”对应的当前筛选说明和命中档案。",
            capture="element:.container+topbar-hidden",
        )
        page.click("#reset-btn")
        wait_list(page)

        page.click("#add-btn")
        add_modal = page.locator(".modal").last
        add_modal.locator(".modal-head h3").wait_for()
        save_locator(
            add_modal,
            "05-新增档案弹窗.png",
            module="新增与编辑档案",
            figure="图 7-5",
            title="新增档案弹窗",
            purpose="展示档案字段、品类香型字典、图片选择和保存按钮。",
            capture="element:.modal",
        )

        add_modal.locator("[name='name']").fill("狮峰龙井")
        add_modal.locator("[name='pinlei']").select_option("绿茶")
        add_modal.locator("[name='xiangxing']").select_option("豆香")
        add_modal.locator("[name='price']").fill("880")
        add_modal.locator("[name='chandi']").fill("浙江杭州")
        add_modal.locator("[name='year']").fill("2025")
        add_modal.locator("[name='chuanchengren']").fill("翁家山周师傅")
        add_modal.locator("#save-btn").click()
        add_modal.wait_for(state="detached")
        page.locator("#toast-wrap .toast", has_text="新增成功").last.wait_for()
        page.get_by_text("狮峰龙井", exact=True).first.wait_for()
        save_container_with_toast(
            page,
            "06-新增成功结果.png",
            module="新增与编辑档案",
            figure="图 7-6",
            title="新增成功结果",
            purpose="展示档案保存成功提示和新增记录进入列表。",
            capture="viewport-clip:container+toast",
        )

        page.fill("#q-keyword", "西湖龙井")
        page.locator("#filter-form button[type='submit']").click()
        wait_list(page)
        page.locator("#chaye-tbody tr").first.locator("button[data-act='view']").first.click()
        detail_modal = page.locator(".modal").last
        detail_modal.locator(".modal-head h3").wait_for()
        first_title = detail_modal.locator(".modal-head h3").inner_text()
        save_locator(
            detail_modal,
            "07-档案详情.png",
            module="档案详情",
            figure="图 7-7",
            title="档案详情",
            purpose="展示产品图片、完整字段、同品类档案和关闭按钮。",
            capture="element:.modal",
        )

        related = detail_modal.locator("[data-related]").first
        related.wait_for()
        related.click()
        page.wait_for_function(
            "(oldTitle) => { const h = document.querySelector('.modal .modal-head h3'); "
            "return h && h.textContent !== oldTitle; }",
            arg=first_title,
        )
        switched_modal = page.locator(".modal").last
        save_locator(
            switched_modal,
            "08-详情切换结果.png",
            module="档案详情",
            figure="图 7-8",
            title="同品类切换结果",
            purpose="展示从同品类档案切换到另一条完整档案。",
            capture="element:.modal",
        )
        close_modal(page)
        page.click("#reset-btn")
        wait_list(page)
        wait_for_no_toasts(page)

        checks = page.locator("#chaye-tbody .row-check")
        checks.nth(0).check()
        checks.nth(1).check()
        page.wait_for_function(
            "() => document.querySelector('#selected-tip').textContent.includes('已选 2 条')"
        )
        save_container_clean(
            page,
            "09-批量选择状态.png",
            module="归档、恢复与删除",
            figure="图 7-9",
            title="批量选择状态",
            purpose="展示勾选两条档案后的已选提示和批量操作按钮。",
            capture="element:.container+topbar-hidden",
        )

        page.click("#batch-archive-btn")
        confirm = page.locator(".modal").last
        confirm.locator("button[data-act='ok']").click()
        page.locator("#toast-wrap .toast", has_text="已归档 2 条").last.wait_for()
        page.click("#status-tabs button[data-status='已归档']")
        wait_list(page)
        save_container_with_toast(
            page,
            "10-批量归档结果.png",
            module="归档、恢复与删除",
            figure="图 7-10",
            title="批量归档结果",
            purpose="展示批量归档成功提示和已归档页签中的记录。",
            capture="viewport-clip:container+toast",
        )

        page.click("#import-btn")
        import_modal = page.locator(".modal").last
        import_modal.locator(".modal-head h3", has_text="批量导入档案").wait_for()
        save_locator(
            import_modal,
            "11-导入弹窗.png",
            module="CSV批量导入",
            figure="图 7-11",
            title="导入弹窗",
            purpose="展示CSV文件选择、重复处理方式、检查数据与开始导入按钮。",
            capture="element:.modal",
        )
        import_modal.locator("#csv-file").set_input_files(str(IMPORT_FILE))
        import_modal.locator("#preview-import").click()
        import_modal.locator("#import-result:not(.hide)").wait_for(timeout=10_000)
        import_text = import_modal.locator("#import-result").inner_text()
        assert "共 3 行" in import_text, import_text
        assert "有问题 2 行" in import_text, import_text
        save_locator(
            import_modal,
            "12-导入检查结果.png",
            module="CSV批量导入",
            figure="图 7-12",
            title="导入检查结果",
            purpose="展示编码、总行数、可导入数量和两条问题行说明。",
            capture="element:.modal",
        )
        close_modal(page)

        page.click("#status-tabs button[data-status='']")
        wait_list(page)
        wait_for_no_toasts(page)
        page.click("#export-btn")
        export_modal = page.locator(".modal").last
        export_modal.locator(".modal-head h3", has_text="导出档案").wait_for()
        page.wait_for_function(
            "() => { const t = document.querySelector('#export-count-tip'); "
            "return t && t.textContent && !t.textContent.includes('正在统计'); }"
        )
        save_locator(
            export_modal,
            "13-导出弹窗.png",
            module="按条件导出CSV",
            figure="图 7-13",
            title="导出弹窗",
            purpose="展示当前条件导出条数、字段选择、编码和开始导出按钮。",
            capture="element:.modal",
        )
        with page.expect_download(timeout=15_000) as download_info:
            export_modal.locator("#export-run").click()
        download = download_info.value
        download.save_as(str(EXPORT_FILE))
        page.locator("#toast-wrap .toast", has_text="导出文件已开始下载").last.wait_for()
        save_container_with_toast(
            page,
            "14-导出开始提示.png",
            module="按条件导出CSV",
            figure="图 7-14",
            title="导出开始提示",
            purpose="展示点击开始导出后的文件下载提示。",
            capture="viewport-clip:container+toast",
        )

        page.click("#overview-btn")
        overview = page.locator(".modal").last
        overview.locator(".modal-head h3", has_text="档案数据概况").wait_for()
        overview.locator(".stat-cards").wait_for()
        raw_overview = RUN_DIR / "_overview_full.png"
        overview.screenshot(path=str(raw_overview))
        with Image.open(raw_overview) as image:
            top_height = min(image.height, 720)
            cropped = image.crop((0, 0, image.width, top_height))
            top_path = SHOT_DIR / "15-数据概况上半部.png"
            cropped.save(top_path)
        add_record(
            module="数据概况与数据体检",
            figure="图 7-15",
            title="数据概况上半部",
            file_name="15-数据概况上半部.png",
            purpose="展示范围页签、数量价格卡片、价格极值和录入趋势。",
            capture="element:.modal+crop-top",
            path=top_path,
        )

        check_section = overview.locator(".overview-section").filter(has_text="数据体检").last
        check_section.scroll_into_view_if_needed()
        section_box = check_section.bounding_box()
        if not section_box:
            raise RuntimeError("无法取得数据体检区域范围")
        check_path = SHOT_DIR / "16-数据体检区域.png"
        page.screenshot(
            path=str(check_path),
            clip={
                "x": max(0, section_box["x"] - 10),
                "y": max(0, section_box["y"] - 10),
                "width": min(780, section_box["width"] + 20),
                "height": section_box["height"] + 20,
            },
        )
        add_record(
            module="数据概况与数据体检",
            figure="图 7-16",
            title="数据体检区域",
            purpose="展示硬性错误、可完善项、数量、说明和缺图筛选入口。",
            capture="viewport-clip:overview-section",
            path=check_path,
            file_name="16-数据体检区域.png",
        )
        close_modal(page)

        page.click("#user-btn")
        page.locator("#user-menu button[data-menu='about']").click()
        about = page.locator(".modal").last
        about.locator(".modal-head h3", has_text="关于系统").wait_for()
        save_locator(
            about,
            "17-关于系统弹窗.png",
            module="系统维护",
            figure="图 7-17",
            title="关于系统弹窗",
            purpose="展示版本、端口、数据库、备份、日志信息和维护按钮。",
            capture="element:.modal",
        )
        about.locator("#do-backup").click()
        about.locator("#about-result:not(.hide)").wait_for(timeout=10_000)
        backup_text = about.locator("#about-result").inner_text()
        assert "备份完成：" in backup_text, backup_text
        save_locator(
            about,
            "18-备份完成结果.png",
            module="系统维护",
            figure="图 7-18",
            title="备份完成结果",
            purpose="展示立即备份后的备份文件名和大小。",
            capture="element:.modal",
        )

        final_text = page.locator("body").inner_text()
        for forbidden in ("UI测试", "导入测试"):
            assert forbidden not in final_text, forbidden

        context.close()
        browser.close()

    manifest = {
        "status": "ok",
        "method": "browser-automation",
        "software_name": "茶人圈茶叶商品档案管理系统",
        "version": "V1.0",
        "base_url": BASE_URL,
        "browser": "Microsoft Edge (Playwright chromium channel=msedge, headless=True)",
        "viewport": {"width": 1440, "height": 1300},
        "runtime_data": {
            "data_dir": str(RUN_DIR / "data"),
            "upload_dir": str(PROJECT_ROOT / "uploads"),
            "isolated_database": True,
            "reason": "截图涉及新增、批量归档和备份操作，使用独立数据库避免污染项目默认数据。",
        },
        "initial_data": {
            "total": 20,
            "on_sale": 19,
            "archived": 1,
            "checked_before_capture": True,
            "forbidden_terms_absent": ["UI测试", "导入测试"],
        },
        "side_effects": [
            "新增临时档案“狮峰龙井”，仅用于新增成功截图。",
            "批量归档2条临时运行数据，仅用于归档结果截图。",
            "执行CSV导入检查，未正式导入，不改变档案数据。",
            "下载当前条件导出CSV至截图运行数据目录。",
            "在关于系统执行一次立即备份，生成manual-时间戳.db。",
        ],
        "screenshots": records,
        "errors": [],
    }
    manifest_path = SHOT_DIR / "截图清单.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (RUN_DIR / "截图任务结果.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"OK screenshots: {len(records)} -> {SHOT_DIR}")


if __name__ == "__main__":
    main()
