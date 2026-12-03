#!/usr/bin/env python3
"""Build final DOCX files (application form, code material, manual) from confirmed Markdown drafts."""

from __future__ import annotations

import argparse
import copy
import html
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from common import CODE_LAYOUT, ensure_dir, read_json, safe_filename

try:
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
    from docx.enum.style import WD_STYLE_TYPE
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Inches, Pt, RGBColor

    DOCX_AVAILABLE = True
except Exception:
    DOCX_AVAILABLE = False


BLACK_RGB = "000000"


def strip_markdown_links(text: str) -> str:
    text = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = re.sub(r"<(https?://[^>]+)>", r"\1", text)
    return text


def parse_application_lines(md_path: Path) -> tuple[list[str], list[str]]:
    lines = md_path.read_text(encoding="utf-8-sig").splitlines()
    fields = [line.strip() for line in lines if line.strip().startswith("➤")]
    warnings = [line for line in fields if "待用户确认" in line]
    return fields, warnings


def parse_application_field(md_path: Path, field_name: str) -> str:
    if not md_path.exists():
        return ""
    prefix = f"➤{field_name}："
    for line in md_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith(prefix):
            return stripped[len(prefix) :].strip()
    return ""


def application_version(draft_dir: Path) -> str:
    version = parse_application_field(draft_dir / "申请表信息.md", "版本号")
    if "待用户确认" in version:
        return ""
    return version


def application_software_name(draft_dir: Path) -> str:
    name = parse_application_field(draft_dir / "申请表信息.md", "软件全称")
    if "待用户确认" in name:
        return ""
    return name


APPLICATION_DOCX_NAME = "申请表信息.docx"
APPLICATION_TITLE = "软件著作权登记申请表信息"
APPLICATION_NOTE = (
    "本表按中国版权保护中心登记申请表的填报顺序整理，字段值取自已确认的草稿申请表信息。"
    "提交时按平台页面逐项录入，两边须保持一致。"
)


def parse_application_rows(md_path: Path) -> tuple[list[tuple[str, str]], list[str]]:
    """把草稿中以「➤字段：值」开头的行拆成 (字段名, 字段值) 序列。

    字段行的行首箭头予以保留：正式 Word 与草稿采用同一书写格式，
    verify_materials.py 与 convert_to_pdf.py 才能用同一条正则读取字段。
    """
    lines, warnings = parse_application_lines(md_path)
    rows: list[tuple[str, str]] = []
    for line in lines:
        body = line[1:] if line.startswith("➤") else line
        name, _, value = body.partition("：")
        rows.append((name.strip(), value.strip()))
    return rows, warnings


def build_application_docx_python(rows: list[tuple[str, str]], out_path: Path) -> None:
    document = Document()
    configure_a4(document)
    set_normal_font(document, "SimSun", 10.5)
    set_style_black(document)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(4)
    title_run = title.add_run(APPLICATION_TITLE)
    set_run_font(title_run, "SimHei", 18)
    title_run.font.bold = True

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(14)
    subtitle_run = subtitle.add_run("——登记申请表填报信息整理——")
    set_run_font(subtitle_run, "SimHei", 10.5)

    note = document.add_paragraph()
    note.paragraph_format.space_after = Pt(12)
    note.paragraph_format.line_spacing = 1.4
    note_run = note.add_run(APPLICATION_NOTE)
    set_run_font(note_run, "SimSun", 9)

    for name, value in rows:
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_before = Pt(2)
        paragraph.paragraph_format.space_after = Pt(2)
        paragraph.paragraph_format.line_spacing = 1.5
        head_run = paragraph.add_run(f"➤{name}：")
        set_run_font(head_run, "SimSun", 10.5)
        head_run.font.bold = True
        value_run = paragraph.add_run(value)
        set_run_font(value_run, "SimSun", 10.5)

    force_black_document(document)
    document.save(out_path)


def build_application_docx_ooxml(rows: list[tuple[str, str]], out_path: Path) -> None:
    body = [
        paragraph_xml(APPLICATION_TITLE, font="SimHei", size_half_points=36, align="center", line_twips=420, bold=True),
        paragraph_xml("——登记申请表填报信息整理——", font="SimHei", size_half_points=21, align="center", line_twips=360),
        "",
        paragraph_xml(APPLICATION_NOTE, size_half_points=18, line_twips=300),
        "",
    ]
    for name, value in rows:
        body.append(paragraph_xml(f"➤{name}：{value}", size_half_points=21, line_twips=360))
    minimal_docx(out_path, "".join(body))


def write_application_docx(draft_dir: Path, out_dir: Path) -> tuple[Path | None, list[str]]:
    """把草稿申请表信息写成正式 Word（原 TXT 版已取消）。

    取消 TXT 的原因：TXT 无法体现字段层次，用户补全与提交时都要在纯文本里找位置；
    Word 版按平台表单顺序逐条列出字段，可直接对照录入。字段行格式与草稿保持一致，
    下游校验与 PDF 转换仍按同一条正则解析。
    """
    md_path = draft_dir / "申请表信息.md"
    if not md_path.exists():
        return None, ["缺少草稿/申请表信息.md"]
    rows, warnings = parse_application_rows(md_path)
    ensure_dir(out_dir)
    out_path = out_dir / APPLICATION_DOCX_NAME
    if DOCX_AVAILABLE:
        build_application_docx_python(rows, out_path)
    else:
        build_application_docx_ooxml(rows, out_path)
    normalize_docx_text_color(out_path)
    return out_path, warnings


def read_json_if_exists(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return read_json(path)


def confirmation_issues(workdir: Path) -> list[str]:
    draft_dir = workdir / "草稿"
    issues: list[str] = []

    business = read_json_if_exists(draft_dir / "业务理解.json")
    if not business or not business.get("user_confirmed"):
        issues.append("业务理解尚未确认：须确认 草稿/业务理解.md 后记录 `business` 确认点")

    selection = read_json_if_exists(draft_dir / "代码文件选择.json")
    if not selection or not selection.get("user_confirmed"):
        issues.append("代码文件选择尚未确认：须确认 草稿/代码文件选择.json 后记录 `code-selection` 确认点")

    screenshot = read_json_if_exists(workdir / "截图方式确认.json")
    if not screenshot.get("screenshot_method_confirmed"):
        issues.append("截图方式尚未确认：须先选定截图方式，再记录 `screenshot-method` 确认点")

    app_md = draft_dir / "申请表信息.md"
    if app_md.exists():
        _, warnings = parse_application_lines(app_md)
        if warnings:
            issues.append("申请表信息仍包含「待用户确认」字段")
    else:
        issues.append("缺少 草稿/申请表信息.md")

    app_confirmation = read_json_if_exists(draft_dir / "申请表字段确认.json")
    if not app_confirmation.get("application_fields_confirmed"):
        issues.append("申请表字段尚未确认：须补全字段后记录 `application-fields` 确认点")

    markdown_confirmation = read_json_if_exists(draft_dir / "最终生成确认.json")
    if not markdown_confirmation.get("markdown_confirmed"):
        issues.append("Markdown 草稿尚未最终确认：须确认全部草稿后记录 `markdown` 确认点")

    return issues


def parse_code_pages(md_path: Path) -> list[tuple[int, list[str]]]:
    pages: list[tuple[int, list[str]]] = []
    current_no: int | None = None
    current_lines: list[str] = []
    in_fence = False

    for raw in md_path.read_text(encoding="utf-8").splitlines():
        page_match = re.match(r"^##\s+第\s*(\d+)\s*页", raw.strip())
        if page_match:
            if current_no is not None:
                pages.append((current_no, current_lines))
            current_no = int(page_match.group(1))
            current_lines = []
            in_fence = False
            continue
        if raw.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if current_no is not None and in_fence:
            current_lines.append(raw)

    if current_no is not None:
        pages.append((current_no, current_lines))
    return pages


def set_run_font(run: Any, name: str, size_pt: float) -> None:
    run.font.name = name
    run.font.size = Pt(size_pt)
    try:
        run.font.color.rgb = RGBColor(0, 0, 0)
    except Exception:
        pass
    try:
        run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    except Exception:
        pass


def set_normal_font(document: Any, name: str = "SimSun", size_pt: float = 10.5) -> None:
    style = document.styles["Normal"]
    style.font.name = name
    style.font.size = Pt(size_pt)
    try:
        style.font.color.rgb = RGBColor(0, 0, 0)
    except Exception:
        pass
    try:
        style._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    except Exception:
        pass


def set_style_black(document: Any) -> None:
    for style_name in ("Normal", "Heading 1", "Heading 2", "Heading 3", "List Bullet", "List Number"):
        try:
            document.styles[style_name].font.color.rgb = RGBColor(0, 0, 0)
        except Exception:
            pass


def force_black_document(document: Any) -> None:
    set_style_black(document)
    containers = [document]
    for section in document.sections:
        containers.extend([section.header, section.footer])
    for container in containers:
        for paragraph in container.paragraphs:
            for run in paragraph.runs:
                try:
                    run.font.color.rgb = RGBColor(0, 0, 0)
                except Exception:
                    pass
        for table in container.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            try:
                                run.font.color.rgb = RGBColor(0, 0, 0)
                            except Exception:
                                pass


def configure_a4(document: Any) -> None:
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(2.54)


def configure_code_a4(document: Any) -> None:
    # 数值一律取自 common.CODE_LAYOUT，与 render_code_pdf.py 共用同一来源。
    section = document.sections[0]
    section.page_width = Cm(CODE_LAYOUT.page_width_cm)
    section.page_height = Cm(CODE_LAYOUT.page_height_cm)
    section.top_margin = Cm(CODE_LAYOUT.margin_top_cm)
    section.bottom_margin = Cm(CODE_LAYOUT.margin_bottom_cm)
    section.left_margin = Cm(CODE_LAYOUT.margin_left_cm)
    section.right_margin = Cm(CODE_LAYOUT.margin_right_cm)
    # 页眉距顶须与 common.CODE_LAYOUT 一致：保持 0.3cm，避免侵入正文导致页眉与首行黏连。
    section.header_distance = Cm(CODE_LAYOUT.header_distance_cm)


def add_page_field(paragraph: Any) -> None:
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    result = OxmlElement("w:t")
    result.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")

    for element in (begin, instr, separate, result, end):
        run = paragraph.add_run()
        run._r.append(element)
        set_run_font(run, "SimSun", CODE_LAYOUT.header_font_size_pt)


def add_total_pages_field(paragraph: Any, field_name: str = "NUMPAGES") -> None:
    """Insert a NUMPAGES (or SECTIONPAGES) field run, mirroring add_page_field()'s PAGE field.

    Used only by the operation manual header (via set_code_header's
    show_total_pages=True) to report the document's total page count.
    操作手册页码自目录起算，故改用 SECTIONPAGES，只统计当前节页数，
    与"第 X 页"的序号口径一致。
    """
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instr.text = f" {field_name} "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    result = OxmlElement("w:t")
    result.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")

    for element in (begin, instr, separate, result, end):
        run = paragraph.add_run()
        run._r.append(element)
        set_run_font(run, "SimSun", CODE_LAYOUT.header_font_size_pt)


def set_code_header(
    document: Any,
    software_name: str,
    version: str,
    show_total_pages: bool = False,
    total_pages_field: str = "NUMPAGES",
) -> None:
    section = document.sections[0]
    section.header.is_linked_to_previous = False
    header = section.header
    header.paragraphs[0].text = "" if header.paragraphs else None

    # Build a two-column header: software name on the left, page number on the right.
    table = header.add_table(rows=1, cols=2, width=Cm(17.5))
    table.autofit = True
    left_cell = table.rows[0].cells[0]
    right_cell = table.rows[0].cells[1]

    left_para = left_cell.paragraphs[0]
    left_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    left_para.paragraph_format.space_before = Pt(0)
    left_para.paragraph_format.space_after = Pt(0)
    left_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    left_para.paragraph_format.line_spacing = Pt(CODE_LAYOUT.header_line_pt)
    left_run = left_para.add_run(f"{software_name} {version}")
    set_run_font(left_run, "SimSun", CODE_LAYOUT.header_font_size_pt)

    right_para = right_cell.paragraphs[0]
    right_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    right_para.paragraph_format.space_before = Pt(0)
    right_para.paragraph_format.space_after = Pt(0)
    right_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    right_para.paragraph_format.line_spacing = Pt(CODE_LAYOUT.header_line_pt)
    prefix = right_para.add_run("第 ")
    set_run_font(prefix, "SimSun", CODE_LAYOUT.header_font_size_pt)
    add_page_field(right_para)
    if show_total_pages:
        # Operation manual only (see set_manual_header): "第 X 页 共 Y 页".
        # Code materials keep the plain "第 X 页" format via the default
        # show_total_pages=False, so this branch never touches their output.
        mid = right_para.add_run(" 页 共 ")
        set_run_font(mid, "SimSun", CODE_LAYOUT.header_font_size_pt)
        add_total_pages_field(right_para, total_pages_field)
    suffix = right_para.add_run(" 页")
    set_run_font(suffix, "SimSun", CODE_LAYOUT.header_font_size_pt)

    # Remove borders from the header table
    for cell in table.rows[0].cells:
        tc_pr = cell._tc.get_or_add_tcPr()
        tc_borders = OxmlElement("w:tcBorders")
        for border_name in ("top", "left", "bottom", "right"):
            border = OxmlElement(f"w:{border_name}")
            border.set(qn("w:val"), "nil")
            tc_borders.append(border)
        tc_pr.append(tc_borders)


def set_manual_header(document: Any, software_name: str, version: str) -> None:
    """Operation-manual header: same two-column layout as set_code_header(),
    with the right column extended to "第 X 页 共 Y 页" (adds a NUMPAGES
    field). Code materials call set_code_header() directly and are
    unaffected, since show_total_pages there defaults to False.

    操作手册的页码自目录起算，封面不参与编号，故此处使用 SECTIONPAGES
    统计当前节（目录起）页数，而非整篇 NUMPAGES；否则"共 Y 页"会多出
    封面一页，与页码序号对不上。
    """
    set_code_header(document, software_name, version, show_total_pages=True, total_pages_field="SECTIONPAGES")


def set_cover_header(document: Any, software_name: str, version: str) -> None:
    """封面页眉只保留左侧「软件全称 版本号」，右侧页码区域留空。

    封面独立成节后调用：封面节取消与上一节的页眉链接，使用自己的页眉，
    因此去掉页码不会影响目录与正文的「第 X 页 共 Y 页」。两列表格布局与
    set_code_header() 一致，仅右侧单元格不写入任何文字或域。
    """
    cover_section = document.sections[0]
    cover_section.header.is_linked_to_previous = False
    header = cover_section.header
    if header.paragraphs:
        header.paragraphs[0].text = ""
    for table in list(header.tables):
        table._element.getparent().remove(table._element)

    table = header.add_table(rows=1, cols=2, width=Cm(17.5))
    table.autofit = True

    left_para = table.rows[0].cells[0].paragraphs[0]
    left_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    left_para.paragraph_format.space_before = Pt(0)
    left_para.paragraph_format.space_after = Pt(0)
    left_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    left_para.paragraph_format.line_spacing = Pt(CODE_LAYOUT.header_line_pt)
    left_run = left_para.add_run(f"{software_name} {version}")
    set_run_font(left_run, "SimSun", CODE_LAYOUT.header_font_size_pt)

    # 右侧单元格保留同样的对齐与行距，但不放页码，视觉上与正文页眉对齐。
    right_para = table.rows[0].cells[1].paragraphs[0]
    right_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    right_para.paragraph_format.space_before = Pt(0)
    right_para.paragraph_format.space_after = Pt(0)
    right_para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    right_para.paragraph_format.line_spacing = Pt(CODE_LAYOUT.header_line_pt)


def split_cover_into_own_section(document: Any, cover_last_paragraph: Any) -> None:
    """把封面独立成一个节，使页码自目录起算。

    封面页通常不参与页码编号（目录为第 1 页，正文顺延）。做法是在封面最后
    一段的 pPr 中插入 sectPr，形成新节：其 sectPr 复制正文节的页面设置，
    并把节类型设为 nextPage 使目录另起一页。封面节随后由 set_cover_header()
    挂上独立页眉（仅左侧名称版本、无页码）。正文节设置 w:pgNumType start="1"，
    使目录页显示为第 1 页。

    sectPr 在 OOXML 中必须位于段落 pPr 内、且是 pPr 的最后一个子元素；
    python-docx 的 get_or_add_sectPr 已按此顺序插入。
    """
    body_sect_pr = document.element.body.find(qn("w:sectPr"))
    if body_sect_pr is None:
        return

    # 复制正文节的页面设置（纸张、页边距、分栏、文档网格），不带页眉引用。
    cover_sect_pr = cover_last_paragraph._p.get_or_add_pPr().get_or_add_sectPr()
    for tag in ("w:pgSz", "w:pgMar", "w:cols", "w:docGrid"):
        source = body_sect_pr.find(qn(tag))
        if source is not None:
            cover_sect_pr.append(copy.deepcopy(source))

    # 节类型：下一页。此元素须排在 sectPr 子元素首位（页眉/页脚引用之后）。
    section_type = OxmlElement("w:type")
    section_type.set(qn("w:val"), "nextPage")
    insert_at = 0
    for index, child in enumerate(cover_sect_pr):
        if child.tag in (qn("w:headerReference"), qn("w:footerReference")):
            insert_at = index + 1
    cover_sect_pr.insert(insert_at, section_type)

    # 正文节页码从 1 重新起算（目录为第 1 页）。
    # pgNumType 在 OOXML 中须位于 cols/docGrid 之前，否则 Word 可能判定文档损坏。
    pg_num_type = OxmlElement("w:pgNumType")
    pg_num_type.set(qn("w:start"), "1")
    anchor = None
    for tag in ("w:cols", "w:docGrid"):
        found = body_sect_pr.find(qn(tag))
        if found is not None:
            anchor = found
            break
    if anchor is not None:
        anchor.addprevious(pg_num_type)
    else:
        body_sect_pr.append(pg_num_type)


def add_toc_field(document: Any) -> None:
    """Insert a Word-native, clickable table of contents after the manual's
    main title.

    python-docx has no built-in TOC helper, so the field is built by hand
    from the same fldChar begin/separate/end + instrText primitives that
    add_page_field() uses for the PAGE field. The ``\\o "2-2"`` switch
    restricts the TOC to Heading 2 paragraphs only (the fifteen "一、xxx"
    ... "十五、xxx" chapter headings produced by build_manual_docx_python
    for markdown "## " lines); the level-1 document title itself uses
    Heading 1 and is therefore excluded. ``\\h`` makes entries clickable
    hyperlinks, ``\\z`` hides tab leaders/page numbers in web layout, and
    ``\\u`` builds entries from paragraph outline level as a fallback.

    The field's cached result is left as placeholder text instructing the
    reader to update it; enable_auto_update_fields() (called by
    build_manual_docx_python) additionally sets the document to refresh
    all fields automatically when opened in Word, so in practice the
    reader does not need to do this manually.
    """
    label = document.add_paragraph()
    label_run = label.add_run("目录")
    set_run_font(label_run, "SimHei", 14)
    label_run.font.bold = True
    label.paragraph_format.space_before = Pt(12)
    label.paragraph_format.space_after = Pt(6)

    toc_paragraph = document.add_paragraph()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    begin.set(qn("w:dirty"), "true")
    instr = OxmlElement("w:instrText")
    instr.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instr.text = ' TOC \\o "2-2" \\h \\z \\u '
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    placeholder.text = "请在 Word 中右键选择“更新域”以生成目录"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")

    for element in (begin, instr, separate, placeholder, end):
        run = toc_paragraph.add_run()
        run._r.append(element)
        set_run_font(run, "SimSun", 10.5)

    # 正文首章的分页由文档构建阶段对第一个 Heading 1 设置 page_break_before 完成，
    # 不再插入额外的空段落分页符，避免目录与正文之间出现空白页。


def enable_auto_update_fields(document: Any) -> None:
    """Set the document to refresh all fields (TOC/PAGE/NUMPAGES) when
    opened in Word, so the reader never has to press F9 or right-click
    "update field" by hand.

    python-docx has no dedicated API for this, so the setting is written
    directly as ``<w:updateFields w:val="true"/>`` into word/settings.xml.
    Per the CT_Settings sequence in ECMA-376, updateFields is ordered
    after the savePreviewPicture/schema-validation flag group and before
    the compat block; python-docx's default template does not emit the
    elements in between, so inserting immediately before the existing
    w:compat element keeps the document's element order valid.
    """
    settings_root = document.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    compat = settings_root.find(qn("w:compat"))
    if compat is not None:
        compat.addprevious(update_fields)
    else:
        settings_root.append(update_fields)


def build_code_docx_python(md_path: Path, out_path: Path, software_name: str, version: str) -> None:
    pages = parse_code_pages(md_path)
    if not pages:
        raise RuntimeError(f"No code pages parsed from {md_path}")

    document = Document()
    configure_code_a4(document)
    set_normal_font(document, "Consolas", CODE_LAYOUT.body_font_size_pt)
    set_style_black(document)
    set_code_header(document, software_name, version)

    # 后30页文档页码从31开始，实现前后文档连续编号1-60
    start_page_no = pages[0][0] if pages else 1
    if start_page_no != 1:
        pg_num_type = OxmlElement("w:pgNumType")
        pg_num_type.set(qn("w:start"), str(start_page_no))
        document.sections[0]._sectPr.append(pg_num_type)

    for index, (page_no, lines) in enumerate(pages):
        for line in lines:
            p = document.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            p.paragraph_format.line_spacing = Pt(CODE_LAYOUT.body_line_pt)
            run = p.add_run(line if line else " ")
            set_run_font(run, "Consolas", CODE_LAYOUT.body_font_size_pt)
        if index != len(pages) - 1:
            # 嵌入式分页符：避免 add_page_break() 产生多余空段落导致空白页
            run = p.add_run()
            br = OxmlElement('w:br')
            br.set(qn('w:type'), 'page')
            run._r.append(br)

    force_black_document(document)
    document.save(out_path)


def paragraph_xml(text: str, font: str = "SimSun", size_half_points: int = 21, align: str | None = None, line_twips: int = 240, bold: bool = False) -> str:
    align_xml = f'<w:jc w:val="{align}"/>' if align else ""
    bold_xml = "<w:b/>" if bold else ""
    escaped = html.escape(text)
    # pPr 子元素按 OOXML 架构顺序书写：spacing 在 jc 之前，反序时 Word 可能提示文档损坏。
    return (
        "<w:p>"
        f"<w:pPr><w:spacing w:after=\"0\" w:line=\"{line_twips}\" w:lineRule=\"exact\"/>{align_xml}</w:pPr>"
        "<w:r>"
        f"<w:rPr><w:rFonts w:ascii=\"{font}\" w:hAnsi=\"{font}\" w:eastAsia=\"{font}\"/>"
        f"{bold_xml}<w:color w:val=\"{BLACK_RGB}\"/>"
        f"<w:sz w:val=\"{size_half_points}\"/><w:szCs w:val=\"{size_half_points}\"/></w:rPr>"
        f"<w:t xml:space=\"preserve\">{escaped}</w:t>"
        "</w:r>"
        "</w:p>"
    )


def page_break_xml() -> str:
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def page_field_runs_xml() -> str:
    return (
        '<w:r><w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/>'
        f'<w:color w:val="{BLACK_RGB}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>'
        '<w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/>'
        f'<w:color w:val="{BLACK_RGB}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>'
        '<w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/>'
        f'<w:color w:val="{BLACK_RGB}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>'
        '<w:fldChar w:fldCharType="separate"/></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/>'
        f'<w:color w:val="{BLACK_RGB}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>'
        '<w:t>1</w:t></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/>'
        f'<w:color w:val="{BLACK_RGB}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>'
        '<w:fldChar w:fldCharType="end"/></w:r>'
    )


def header_xml(header_text: str) -> str:
    """Build a two-column header: software name left, page number right."""
    escaped = html.escape(header_text)
    # Use a borderless table for left/right alignment in header
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:tbl>
    <w:tblPr>
      <w:tblW w:w="5000" w:type="pct"/>
      <w:tblBorders>
        <w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/>
      </w:tblBorders>
    </w:tblPr>
    <w:tr>
      <w:tc>
        <w:p>
          <w:pPr><w:jc w:val="left"/><w:spacing w:after="0" w:line="240" w:lineRule="exact"/></w:pPr>
          <w:r><w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/><w:color w:val="{BLACK_RGB}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">{escaped}</w:t></w:r>
        </w:p>
      </w:tc>
      <w:tc>
        <w:p>
          <w:pPr><w:jc w:val="right"/><w:spacing w:after="0" w:line="240" w:lineRule="exact"/></w:pPr>
          <w:r><w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/><w:color w:val="{BLACK_RGB}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">第 </w:t></w:r>
          {page_field_runs_xml()}
          <w:r><w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/><w:color w:val="{BLACK_RGB}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve"> 页</w:t></w:r>
        </w:p>
      </w:tc>
    </w:tr>
  </w:tbl>
</w:hdr>"""


def minimal_docx(out_path: Path, body_xml: str, header_text: str | None = None, start_page: int = 1) -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""
    header_rel = (
        '<Relationship Id="rIdHeader1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>'
        if header_text
        else ""
    )
    doc_rels = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{header_rel}</Relationships>"""
    styles = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:rPr><w:rFonts w:ascii="SimSun" w:hAnsi="SimSun" w:eastAsia="SimSun"/><w:color w:val="{BLACK_RGB}"/><w:sz w:val="21"/></w:rPr>
  </w:style>
</w:styles>"""
    document = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {body_xml}
      <w:sectPr>
        {'<w:headerReference w:type="default" r:id="rIdHeader1"/>' if header_text else ''}
        {'<w:pgNumType w:start="' + str(start_page) + '"/>' if start_page != 1 else ''}
        <w:pgSz w:w="11906" w:h="16838"/>
        <w:pgMar w:top="{int(CODE_LAYOUT.margin_top_cm * 567)}" w:right="{int(CODE_LAYOUT.margin_right_cm * 567)}" w:bottom="{int(CODE_LAYOUT.margin_bottom_cm * 567)}" w:left="{int(CODE_LAYOUT.margin_left_cm * 567)}" w:header="{int(CODE_LAYOUT.header_distance_cm * 567)}" w:footer="283" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>"""
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        zf.writestr("word/styles.xml", styles)
        zf.writestr("word/document.xml", document)
        if header_text:
            zf.writestr("word/header1.xml", header_xml(header_text))


def force_black_xml(xml: str) -> str:
    xml = re.sub(r"<w:hyperlink\b[^>]*>", "", xml)
    xml = xml.replace("</w:hyperlink>", "")
    xml = re.sub(r"<w:color\b[^>]*/>", f'<w:color w:val="{BLACK_RGB}"/>', xml)

    def ensure_rpr_color(match: re.Match[str]) -> str:
        value = match.group(0)
        if "<w:color" in value:
            return value
        return value.replace("</w:rPr>", f'<w:color w:val="{BLACK_RGB}"/></w:rPr>')

    xml = re.sub(r"<w:rPr\b[^>]*>.*?</w:rPr>", ensure_rpr_color, xml, flags=re.S)
    xml = re.sub(r"<w:r>(?!<w:rPr>)", f'<w:r><w:rPr><w:color w:val="{BLACK_RGB}"/></w:rPr>', xml)
    return xml


def normalize_docx_text_color(docx_path: Path) -> None:
    tmp_path = docx_path.with_suffix(docx_path.suffix + ".tmp")
    color_xml_parts = (
        "word/document.xml",
        "word/styles.xml",
        "word/numbering.xml",
        "word/header",
        "word/footer",
    )
    with zipfile.ZipFile(docx_path, "r") as src, zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename.endswith(".xml") and item.filename.startswith(color_xml_parts):
                text = data.decode("utf-8")
                data = force_black_xml(text).encode("utf-8")
            elif item.filename.endswith(".rels"):
                text = data.decode("utf-8", errors="ignore")
                if "hyperlink" in text:
                    text = re.sub(r'\s*<Relationship\b[^>]*Type="[^"]*/hyperlink"[^>]*/>', "", text)
                    data = text.encode("utf-8")
            dst.writestr(item, data)
    tmp_path.replace(docx_path)


def next_header_part(names: set[str]) -> tuple[str, str]:
    index = 1
    while f"word/header{index}.xml" in names:
        index += 1
    return f"word/header{index}.xml", f"header{index}.xml"


def unique_relationship_id(rels_xml: str, base: str = "rIdManualHeader") -> str:
    if f'Id="{base}"' not in rels_xml:
        return base
    index = 2
    while f'Id="{base}{index}"' in rels_xml:
        index += 1
    return f"{base}{index}"


def add_header_to_existing_docx(docx_path: Path, header_text: str) -> None:
    """Add the same two-column header used by code materials to an existing DOCX."""
    tmp_path = docx_path.with_suffix(docx_path.suffix + ".tmp")
    with zipfile.ZipFile(docx_path, "r") as src:
        names = set(src.namelist())
        header_part, header_target = next_header_part(names)
        rels_xml = src.read("word/_rels/document.xml.rels").decode("utf-8")
        rel_id = unique_relationship_id(rels_xml)

        with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as dst:
            for item in src.infolist():
                data = src.read(item.filename)
                if item.filename == "[Content_Types].xml":
                    text = data.decode("utf-8")
                    override = (
                        f'<Override PartName="/{header_part}" '
                        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
                    )
                    if f'PartName="/{header_part}"' not in text:
                        text = text.replace("</Types>", f"{override}</Types>")
                    data = text.encode("utf-8")
                elif item.filename == "word/_rels/document.xml.rels":
                    text = data.decode("utf-8")
                    relationship = (
                        f'<Relationship Id="{rel_id}" '
                        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" '
                        f'Target="{header_target}"/>'
                    )
                    text = text.replace("</Relationships>", f"{relationship}</Relationships>")
                    data = text.encode("utf-8")
                elif item.filename == "word/document.xml":
                    text = data.decode("utf-8")
                    if "xmlns:r=" not in text:
                        text = text.replace(
                            "<w:document ",
                            '<w:document xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ',
                            1,
                        )
                    header_ref = f'<w:headerReference w:type="default" r:id="{rel_id}"/>'
                    if "<w:headerReference" in text:
                        text = re.sub(r"<w:headerReference\b[^>]*/>", header_ref, text, count=1)
                    else:
                        text = re.sub(r"(<w:sectPr\b[^>]*>)", rf"\1{header_ref}", text, count=1)
                    data = text.encode("utf-8")
                dst.writestr(item, data)
            dst.writestr(header_part, header_xml(header_text))
    tmp_path.replace(docx_path)


def build_code_docx_ooxml(md_path: Path, out_path: Path, software_name: str, version: str) -> None:
    pages = parse_code_pages(md_path)
    if not pages:
        raise RuntimeError(f"No code pages parsed from {md_path}")
    start_page_no = pages[0][0] if pages else 1
    body: list[str] = []
    for index, (page_no, lines) in enumerate(pages):
        for line in lines:
            body.append(paragraph_xml(line if line else " ", font="Consolas", size_half_points=14, line_twips=280))
        if index != len(pages) - 1:
            # 嵌入式分页符：嵌入最后一段的 run 避免多余空段落
            last = body.pop()
            last = last.replace('</w:r></w:p>', '<w:br w:type="page"/></w:r></w:p>')
            body.append(last)
    minimal_docx(out_path, "\n".join(body), header_text=f"{software_name} {version}", start_page=start_page_no)


def add_markdown_table(document: Any, rows: list[list[str]]) -> None:
    if not rows:
        return
    table = document.add_table(rows=1, cols=len(rows[0]))
    table.style = "Table Grid"
    for idx, text in enumerate(rows[0]):
        cell = table.rows[0].cells[idx]
        cell.text = strip_markdown_links(text)
        try:
            run = cell.paragraphs[0].runs[0]
            run.font.bold = True
            run.font.name = "SimSun"
            run.font.color.rgb = RGBColor(0, 0, 0)
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
        except Exception:
            pass
    for row in rows[1:]:
        cells = table.add_row().cells
        for idx, text in enumerate(row[: len(cells)]):
            cells[idx].text = strip_markdown_links(text)
    # 表格行不跨页；最后两行保持在一起，避免末行单独落到下一页。
    row_count = len(table.rows)
    for idx, table_row in enumerate(table.rows):
        tr_pr = table_row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))
        if row_count - 2 <= idx < row_count - 1 and tr_pr.find(qn("w:keepNext")) is None:
            tr_pr.append(OxmlElement("w:keepNext"))


def parse_table_line(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def add_image(document: Any, image_path: Path, caption: str | None = None) -> None:
    if not image_path.exists():
        p = document.add_paragraph()
        run = p.add_run(f"[截图缺失：{image_path}]")
        set_run_font(run, "SimSun", 10.5)
        return
    try:
        size = probe_image_size(image_path)
        if size is not None:
            width_px, height_px = size
            width_in, height_in = fit_image_size(width_px, height_px)
            document.add_picture(str(image_path), width=Inches(width_in), height=Inches(height_in))
            document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            # Real pixel size could not be determined (unsupported format,
            # corrupted file, etc.): fall back to width-only, matching the
            # previous behaviour and letting python-docx infer the height.
            document.add_picture(str(image_path), width=Inches(MANUAL_IMAGE_WIDTH_IN))
            document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            # 图注写入图片同一段落，确保两者永不跨页分离
            picture_p = document.paragraphs[-1]
            picture_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption_run = picture_p.add_run("\n" + caption)
            set_run_font(caption_run, "SimSun", 9)
            picture_p.paragraph_format.keep_with_next = True
            picture_p.paragraph_format.keep_together = True
    except Exception:
        p = document.add_paragraph()
        run = p.add_run(f"[截图无法插入：{image_path}]")
        set_run_font(run, "SimSun", 10.5)


def set_heading_font(paragraph: Any, level: int) -> None:
    """Apply the manual's Chinese heading convention: bold 黑体 (SimHei).

    Level 1 (document title, `#`) is centered and larger (三号/16pt); level 2
    and below (chapter/section headings) stay left-aligned and slightly
    smaller (四号/14pt, 小四/12pt for level 3+). Word's built-in Heading
    styles default to an English sans-serif for the Latin run, which reads
    inconsistently next to the SimSun body text, so every run's font is set
    explicitly here.
    """
    if level <= 1:
        size_pt = 16.0
        alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif level == 2:
        size_pt = 14.0
        alignment = WD_ALIGN_PARAGRAPH.LEFT
    else:
        size_pt = 12.0
        alignment = WD_ALIGN_PARAGRAPH.LEFT

    paragraph.alignment = alignment
    paragraph.paragraph_format.space_before = Pt(12)
    paragraph.paragraph_format.space_after = Pt(6)
    for run in paragraph.runs:
        run.font.name = "SimHei"
        run.font.size = Pt(size_pt)
        run.font.bold = True
        try:
            run.font.color.rgb = RGBColor(0, 0, 0)
        except Exception:
            pass
        try:
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "SimHei")
        except Exception:
            pass


def apply_manual_template_layout(document: Any, software_name: str, version: str) -> None:
    """按模板内置操作手册排版：封面独占页、目录三级、字体层级与图片宽度。"""

    section = document.sections[0]
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.25)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)

    def style_font(name: str, font: str, size: float, bold: bool | None, line: float = 1.3,
                   before: float | None = None, after: float | None = None) -> None:
        style = document.styles[name]
        style.font.name = font
        style.font.size = Pt(size)
        if bold is not None:
            style.font.bold = bold
        rpr = style.element.get_or_add_rPr()
        rfonts = rpr.get_or_add_rFonts()
        for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfonts.set(qn(key), font)
        style.paragraph_format.line_spacing = line
        if before is not None:
            style.paragraph_format.space_before = Pt(before)
        if after is not None:
            style.paragraph_format.space_after = Pt(after)

    style_font("Normal", "宋体", 10.5, None)
    style_font("Heading 1", "黑体", 15, True, before=12, after=6)
    style_font("Heading 2", "黑体", 15, True, before=10, after=4)
    style_font("Heading 3", "宋体", 10.5, True, before=4, after=2)
    style_font("Caption", "宋体", 9, True)

    # 目录字号：一级 12pt 加粗，二级 11pt，三级 10.5pt；行距控制在 2 页内。
    # 条目多时适度收紧行距并取消段后间距，使三级目录在两页内排完；字号不得低于 10.5pt。
    from docx.enum.text import WD_LINE_SPACING as _WLS
    for name, size, bold in (
        ("toc 1", 12, True), ("toc 2", 11, False), ("toc 3", 10.5, False),
    ):
        try:
            toc_style = document.styles[name]
        except KeyError:
            toc_style = document.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        toc_style.base_style = document.styles["Normal"]
        toc_style.font.name = "宋体"
        toc_style.font.size = Pt(size)
        toc_style.font.bold = bold
        toc_style.font.color.rgb = RGBColor(0, 0, 0)
        rf = toc_style.element.get_or_add_rPr().get_or_add_rFonts()
        for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(key), "宋体")
        pf = toc_style.paragraph_format
        pf.line_spacing_rule = _WLS.MULTIPLE
        pf.line_spacing = 1.1
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.left_indent = Pt(0)
        pf.first_line_indent = Pt(0)

    title_p = subtitle_p = toc_label_p = toc_field_p = None
    for para in document.paragraphs[:12]:
        text = para.text.strip()
        has_field = bool(para._p.findall(".//" + qn("w:fldChar")))
        has_toc = any("TOC" in (node.text or "") for node in para._p.findall(".//" + qn("w:instrText")))
        if software_name in text and para.alignment == WD_ALIGN_PARAGRAPH.CENTER and title_p is None:
            title_p = para
        elif ("(操作手册)" in text or "(用户手册)" in text) and subtitle_p is None:
            subtitle_p = para
        elif text in ("目录", "目 录") and toc_label_p is None:
            toc_label_p = para
        elif has_field and has_toc and toc_field_p is None:
            toc_field_p = para

    if title_p is not None and subtitle_p is not None and toc_label_p is not None and toc_field_p is not None:
        for element in (subtitle_p._p, toc_label_p._p, toc_field_p._p):
            element.getparent().remove(element)
        title_p._p.addnext(subtitle_p._p)
        subtitle_p._p.addnext(toc_label_p._p)
        toc_label_p._p.addnext(toc_field_p._p)

        # 封面：标题小一黑体、副标题小二黑体，均居中；标题前留白使封面垂直居中
        title_p.style = document.styles["Normal"]
        title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_p.paragraph_format.space_before = Pt(300)
        title_p.paragraph_format.space_after = Pt(18)
        for run in title_p.runs:
            run.font.name = "黑体"
            run.font.size = Pt(24)
            run.font.bold = True
            run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "黑体")

        subtitle_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle_p.paragraph_format.space_before = Pt(0)
        subtitle_p.paragraph_format.space_after = Pt(0)
        for run in subtitle_p.runs:
            run.font.name = "黑体"
            run.font.size = Pt(18)
            run.font.bold = True
            run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "黑体")

        # 封面独立成节：封面只保留左侧名称版本、不显示页码，目录起算为第 1 页。
        # 节类型为 nextPage，目录因此自动另起一页，不再需要额外的分页符
        # （否则会多出空白页）。
        split_cover_into_own_section(document, subtitle_p)
        set_cover_header(document, software_name, version)

    # 七个一级章、功能模块与子章节分别映射为 Heading 1/2/3，使目录覆盖三级
    for para in document.paragraphs:
        text = para.text.strip()
        if re.match(r"^[一二三四五六七八九十]、", text) and para.style.name == "Heading 2":
            para.style = document.styles["Heading 1"]
        elif re.match(r"^\d+\.\d+\s", text) and para.style.name == "Heading 3":
            para.style = document.styles["Heading 3"]
        elif re.match(r"^\d+\.", text) and para.style.name == "Heading 3":
            para.style = document.styles["Heading 2"]

    # 目录之后，正文第一章另起一页；用标题自身的 page_break_before 实现，
    # 不额外插入空段落，避免空白页。
    first_h1 = next((p for p in document.paragraphs if p.style.name == "Heading 1"), None)
    if first_h1 is not None:
        first_h1.paragraph_format.page_break_before = True

    for para in document.paragraphs:
        for instruction in para._p.findall(".//" + qn("w:instrText")):
            if instruction.text and "TOC" in instruction.text:
                instruction.text = instruction.text.replace('TOC \\o "2-2"', 'TOC \\o "1-3"')

    for shape in document.inline_shapes:
        if shape.width and shape.width.inches > 0:
            ratio = MANUAL_IMAGE_WIDTH_IN / shape.width.inches
            shape.width = Inches(MANUAL_IMAGE_WIDTH_IN)
            shape.height = Inches(round(shape.height.inches * ratio, 2))

    # 排版绑定：取消每个模块的强制分页，让正文自然连续排版，减少空白页。
    # 仅让标题与其后段落保持同页、图片段与图注同页；正文段落不再串成整模块的
    # keep_with_next 长链，避免一整块内容被整体推到下一页而留下大片空白。
    paragraphs = document.paragraphs
    _drawings = ".//" + qn("w:drawing")

    # 检测连续图片组：将相邻的图片段落归为一组，组内全部 keep_with_next=True
    # 使它们尽量排在同一页；同时按组计算总高度，超出单页可用高度时等比缩小。
    _has_drawing = lambda p: bool(p._p.findall(_drawings))
    _image_groups: list[list[int]] = []
    _i = 0
    while _i < len(paragraphs):
        if _has_drawing(paragraphs[_i]):
            _group = [_i]
            _j = _i + 1
            while _j < len(paragraphs) and _has_drawing(paragraphs[_j]):
                _group.append(_j)
                _j += 1
            _image_groups.append(_group)
            _i = _j
        else:
            _i += 1

    # A4 可用正文高度（英寸）：页面高度 11.69in，上下边距各 1.0in → 9.69in
    _page_usable_h = 9.69

    # document.inline_shapes 按文档顺序排列，与图片段落一一对应
    _all_shapes = list(document.inline_shapes)
    _shape_idx = 0

    for _group in _image_groups:
        _group_shapes = []
        for _idx in _group:
            if _shape_idx < len(_all_shapes):
                _group_shapes.append(_all_shapes[_shape_idx])
                _shape_idx += 1

        if _group_shapes:
            _total_h = sum(s.height.inches for s in _group_shapes)
            _total_h += 0.35 * len(_group_shapes)

            if _total_h > _page_usable_h and len(_group_shapes) > 1:
                _scale = _page_usable_h / _total_h
                for shape in _group_shapes:
                    new_w = shape.width.inches * _scale
                    new_h = shape.height.inches * _scale
                    shape.width = Inches(round(new_w, 2))
                    shape.height = Inches(round(new_h, 2))

        # 组内除最后一段外，全部 keep_with_next=True
        for _idx in _group[:-1]:
            paragraphs[_idx].paragraph_format.keep_with_next = True
        paragraphs[_group[-1]].paragraph_format.keep_with_next = False

    for _idx, para in enumerate(paragraphs):
        if para.style.name.startswith("Heading"):
            para.paragraph_format.keep_with_next = True
            para.paragraph_format.keep_together = True
        elif _has_drawing(para):
            para.paragraph_format.keep_together = True
            # keep_with_next 已在图片组循环中设置，此处不再覆盖
        else:
            # 紧邻图片前面的文字段落，与图片绑定同页
            if _idx + 1 < len(paragraphs) and _has_drawing(paragraphs[_idx + 1]):
                para.paragraph_format.keep_with_next = True
            else:
                para.paragraph_format.keep_with_next = False
            para.paragraph_format.keep_together = False

    # 删除紧邻「另起一页标题」之前的空段落，避免目录后多出一张空白页。
    for index in range(len(paragraphs) - 1):
        empty = paragraphs[index]
        if empty.text.strip() or empty._p.findall(_drawings):
            continue
        nxt = paragraphs[index + 1]
        if nxt.style.name.startswith("Heading") and nxt.paragraph_format.page_break_before:
            empty._p.getparent().remove(empty._p)

    for para in section.header.paragraphs:
        for run in para.runs:
            run.font.name = "宋体"
            run.font.size = Pt(9)
    for para in section.footer.paragraphs:
        for run in para.runs:
            run.font.name = "宋体"
            run.font.size = Pt(9)


def build_manual_docx_python(md_path: Path, out_path: Path, base_dir: Path, software_name: str, version: str) -> None:
    document = Document()
    configure_a4(document)
    set_normal_font(document, "SimSun", 10.5)
    set_style_black(document)
    set_manual_header(document, software_name, version)
    # 目录字号：一级加粗 12pt，二级 11pt，三级 10.5pt；行距控制在 2 页内。
    for style_name, size_pt, bold in (
        ("TOC 1", 12, True),
        ("TOC 2", 11, False),
        ("TOC 3", 10.5, False),
        ("toc 1", 12, True),
        ("toc 2", 11, False),
        ("toc 3", 10.5, False),
    ):
        try:
            style = document.styles[style_name]
        except KeyError:
            style = document.styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)
        style.font.name = "SimSun"
        style.font.size = Pt(size_pt)
        style.font.bold = bold
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.line_spacing = 1.1
        style.paragraph_format.space_after = Pt(0)
        style._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "SimSun")
    lines = md_path.read_text(encoding="utf-8-sig").splitlines()
    table_buf: list[list[str]] = []
    in_fence = False

    def flush_table() -> None:
        nonlocal table_buf
        if table_buf:
            data = [row for row in table_buf if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in row)]
            if document.paragraphs:
                document.paragraphs[-1].paragraph_format.keep_with_next = True
            add_markdown_table(document, data)
            table_buf = []

    for line in lines:
        stripped = line.strip()
        stripped = strip_markdown_links(stripped)
        if stripped.startswith("```"):
            flush_table()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped.startswith("<!--") and "截图" in stripped:
            stripped = "【截图预留：请在此处插入当前功能页面或操作结果截图。】"
        if stripped.startswith("|") and stripped.endswith("|"):
            table_buf.append(parse_table_line(stripped))
            continue
        flush_table()
        if not stripped:
            continue
        image_match = re.search(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if image_match:
            add_image(
                document,
                (base_dir / image_match.group(2)).resolve(),
                caption=image_match.group(1) or None,
            )
            continue
        heading = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if heading:
            level = min(len(heading.group(1)), 3)
            p = document.add_heading(heading.group(2), level=level)
            set_heading_font(p, level)
            if level == 1:
                # Document main title (markdown "# ...操作手册"): insert the
                # auto-generated table of contents right after it, before
                # the first real chapter heading ("## 一、相关文档").
                add_toc_field(document)
            continue
        if re.match(r"^[-*+]\s+", stripped):
            p = document.add_paragraph(style="List Bullet")
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(re.sub(r"^[-*+]\s+", "", stripped))
            set_run_font(run, "SimSun", 10.5)
            continue
        if re.match(r"^\d+\.\s+", stripped):
            p = document.add_paragraph(style="List Number")
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(re.sub(r"^\d+\.\s+", "", stripped))
            set_run_font(run, "SimSun", 10.5)
            continue
        p = document.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(21)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(stripped)
        set_run_font(run, "SimSun", 10.5)
    flush_table()
    apply_manual_template_layout(document, software_name, version)
    force_black_document(document)
    enable_auto_update_fields(document)
    document.save(out_path)


def pandoc_available() -> bool:
    return shutil.which("pandoc") is not None


def probe_image_size(path: Path) -> tuple[int, int] | None:
    """Read the true pixel width/height of a JPEG or PNG file using only stdlib.

    pandoc 3.7.0.2 has been observed to silently fail to detect the real
    dimensions of certain baseline JPEGs and fall back to its built-in
    default box (3810000 x 2540000 EMU, i.e. an aspect ratio of 1.5),
    stretching portrait screenshots into a landscape box. Reading the
    dimensions ourselves lets us hand pandoc an explicit, correct
    width/height so it never needs to probe the file itself.

    Returns (width, height) in pixels, or None if the file could not be
    read or its format is not recognised (callers must gracefully fall
    back to the old "let pandoc figure it out" behaviour in that case).
    """
    try:
        data = path.read_bytes()
    except OSError:
        return None

    try:
        # PNG: signature, then an IHDR chunk whose first 8 bytes (after the
        # 4-byte length + 4-byte "IHDR" tag) are big-endian width/height.
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            if len(data) < 24 or data[12:16] != b"IHDR":
                return None
            width, height = struct.unpack(">II", data[16:24])
            if width <= 0 or height <= 0:
                return None
            return width, height

        # JPEG: walk the marker segments looking for a SOFn (start of frame)
        # marker; its payload begins with 1 byte precision, then 2 bytes
        # height, then 2 bytes width, all big-endian.
        if data[:2] == b"\xff\xd8":
            sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
            no_length_markers = {0xD8, 0xD9, 0x01} | set(range(0xD0, 0xD8))
            length = len(data)
            idx = 2
            while idx < length:
                if data[idx] != 0xFF:
                    idx += 1
                    continue
                # skip any 0xFF padding bytes before the real marker byte
                marker_idx = idx + 1
                while marker_idx < length and data[marker_idx] == 0xFF:
                    marker_idx += 1
                if marker_idx >= length:
                    return None
                marker = data[marker_idx]
                idx = marker_idx + 1
                if marker == 0xD9:  # EOI
                    return None
                if marker in no_length_markers:
                    continue
                if idx + 2 > length:
                    return None
                seg_len = struct.unpack(">H", data[idx : idx + 2])[0]
                if seg_len < 2:
                    return None
                if marker in sof_markers:
                    if idx + 7 > length:
                        return None
                    height, width = struct.unpack(">HH", data[idx + 3 : idx + 7])
                    if width <= 0 or height <= 0:
                        return None
                    return width, height
                idx += seg_len
            return None
    except (struct.error, IndexError):
        return None

    return None


IMAGE_REF_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)(\{[^}]*\})?")

# Shared box constraints used by both the pandoc branch (rewrite_image_dimensions)
# and the python-docx branch (add_image), so a portrait screenshot is capped the
# same way regardless of which rendering path is active.
IMAGE_MAX_WIDTH_IN = 5.51
IMAGE_MAX_HEIGHT_IN = 8.8
MANUAL_IMAGE_WIDTH_IN = 5.51


def fit_image_size(
    width_px: int,
    height_px: int,
    max_width_in: float = IMAGE_MAX_WIDTH_IN,
    max_height_in: float = IMAGE_MAX_HEIGHT_IN,
) -> tuple[float, float]:
    """Fit a width_px x height_px image into a max_width_in x max_height_in box.

    Width is first set to max_width_in and height derived from the true
    aspect ratio (binding constraint for landscape-ish images, e.g. web page
    captures). If that derived height would exceed max_height_in (tall,
    narrow portrait phone screenshots), the box is recomputed the other way
    around: height is capped at max_height_in and width is derived from the
    aspect ratio instead, so the image never grows taller than a single page
    allows. Returns (width_in, height_in).
    """
    width_in = max_width_in
    height_in = width_in * height_px / width_px
    if height_in > max_height_in:
        height_in = max_height_in
        width_in = height_in * width_px / height_px
    return width_in, height_in


def rewrite_image_dimensions(
    text: str,
    base_dir: Path,
    max_width_in: float = IMAGE_MAX_WIDTH_IN,
    max_height_in: float = IMAGE_MAX_HEIGHT_IN,
) -> str:
    """Add explicit {width=..in height=..in} attributes to markdown image refs.

    Only touches `![alt](path)` references that do not already carry a
    `{width=...}` attribute. When the referenced file's real pixel size
    can be read (see probe_image_size), the box is capped by both
    max_width_in (matching the python-docx branch's Inches(5.8) rule) and
    max_height_in, and the true aspect ratio is preserved:

    - width is first set to max_width_in and height derived from the real
      aspect ratio (this matches landscape-ish screenshots, e.g. web page
      captures, where the width cap is the binding constraint);
    - if that derived height would exceed max_height_in (this is what
      happens with tall, narrow portrait phone screenshots), the box is
      recomputed the other way around: height is capped at max_height_in
      and width is derived from the aspect ratio instead, so the image
      never gets taller than a single page allows.

    max_height_in defaults to 8.8in. Derivation: an A4 page is 11.69in
    tall; with ~1in top+bottom margins the usable height is ~9.69in.
    Reserving roughly 0.7-1in for the figure's caption/heading and the
    surrounding paragraph spacing (so the caption doesn't get pushed onto
    the next page as an orphan) leaves about 8.8in for the image itself.

    When the size cannot be determined the line is left untouched.
    """

    def replace(match: re.Match[str]) -> str:
        alt, ref_path, existing_attrs = match.group(1), match.group(2), match.group(3)
        if existing_attrs and "width=" in existing_attrs:
            return match.group(0)

        image_path = (base_dir / ref_path).resolve()
        size = probe_image_size(image_path)
        if size is None:
            return match.group(0)
        width_px, height_px = size

        width_in, height_in = fit_image_size(width_px, height_px, max_width_in, max_height_in)
        return f"![{alt}]({ref_path}){{width={width_in:.2f}in height={height_in:.2f}in}}"

    return IMAGE_REF_RE.sub(replace, text)


def build_with_pandoc(md_path: Path, out_path: Path, base_dir: Path | None = None, code_mode: bool = False) -> None:
    if not pandoc_available():
        raise RuntimeError("python-docx is unavailable and pandoc is not installed")
    source = md_path
    tmp_name: str | None = None
    original_text = md_path.read_text(encoding="utf-8")
    text = original_text
    text = re.sub(r"```text\s*\nSTOP_FOR_USER\n.*?```", "", text, flags=re.S)
    text = re.sub(r"<!--[^>]*截图[^>]*-->", "【截图预留：请在此处插入当前功能页面或操作结果截图。】", text)
    text = strip_markdown_links(text)
    if code_mode:
        text = re.sub(r"(?=^##\s+第\s*\d+\s*页)", r"\n\\newpage\n", text, flags=re.M)
    elif base_dir is not None:
        # Only the manual (non-code) path carries screenshots; pre-compute
        # each image's real aspect ratio so pandoc never has to guess it.
        text = rewrite_image_dimensions(text, base_dir)
    if text != original_text:
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as tmp:
            tmp.write(text)
            tmp_name = tmp.name
        source = Path(tmp_name)
    try:
        subprocess.run(["pandoc", "-f", "markdown", "-t", "docx", str(source), "-o", str(out_path)], check=True)
    finally:
        if tmp_name:
            Path(tmp_name).unlink(missing_ok=True)


def build_code_docx(md_path: Path, out_path: Path, software_name: str, version: str) -> None:
    if DOCX_AVAILABLE:
        build_code_docx_python(md_path, out_path, software_name, version)
    else:
        build_code_docx_ooxml(md_path, out_path, software_name, version)
    normalize_docx_text_color(out_path)


def build_manual_docx(md_path: Path, out_path: Path, base_dir: Path, software_name: str, version: str) -> None:
    if DOCX_AVAILABLE:
        build_manual_docx_python(md_path, out_path, base_dir, software_name, version)
    else:
        build_with_pandoc(md_path, out_path, base_dir=base_dir, code_mode=False)
        add_header_to_existing_docx(out_path, f"{software_name} {version}")
    normalize_docx_text_color(out_path)


# 代码鉴别材料的兜底命名：仅在 草稿/代码提取清单.json 缺失或字段不全时使用。
# 抽取环节在无法凑成 30+30 页时会输出降级文件名（如 代码-前21页+后21页.md），
# 该名不在下表之中，故正常路径一律以清单记录的 outputs 为准。
CODE_SPEC_FALLBACK: list[tuple[str, str]] = [
    ("代码-前后各30页.md", "-代码(前30页+后30页).docx"),
    ("代码-全部.md", "-代码(全部).docx"),
]


def _positive_int(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value if value > 0 else None


def code_docx_name(
    safe_name: str, md_name: str, manifest: dict[str, Any], warnings: list[str]
) -> str:
    """Derive the formal docx file name for one extracted code Markdown file.

    命名一律保持 `<软件名>-代码(<段落说明>).docx` 的形状，因为下游的
    verify_materials.py 与 convert_to_pdf.py 都按 `*-代码(*).docx` 定位该材料。
    段落说明按清单的 mode 分三种取值：`front30_back30` 取 front_pages /
    back_pages，`all_under_60_pages` 记为「全部」，`selected_under_60_pages`
    记为「已选部分」（该模式下抽取环节无法确认已选文件覆盖全部候选源码，
    材料不得称「全部」）。上述字段皆不可用时退回按 Markdown 主名推导，并追加警告。
    """
    mode = manifest.get("mode")
    front_pages = _positive_int(manifest.get("front_pages"))
    back_pages = _positive_int(manifest.get("back_pages"))

    if mode == "front30_back30" and front_pages and back_pages:
        return f"{safe_name}-代码(前{front_pages}页+后{back_pages}页).docx"
    if mode == "all_under_60_pages" or md_name == "代码-全部.md":
        return f"{safe_name}-代码(全部).docx"
    if mode == "selected_under_60_pages" or md_name == "代码-已选部分.md":
        rendered = manifest.get("rendered_pages")
        warnings.append(
            f"代码材料按「已选部分」生成：清单 mode={mode!r}，实际渲染 {rendered} 页，不足 60 页，"
            "且抽取环节无法确认已选文件覆盖全部候选源码，故材料名与标题均不称「全部」。"
            "如须按全部代码材料提交，应先核对 草稿/代码文件选择.json 后重新运行 extract_code_material.py"
        )
        return f"{safe_name}-代码(已选部分).docx"

    stem = Path(md_name).stem
    segment = stem[len("代码-") :] if stem.startswith("代码-") else stem
    warnings.append(
        f"草稿/代码提取清单.json 的 mode/front_pages/back_pages 字段不完整（mode={mode!r}、"
        f"front_pages={manifest.get('front_pages')!r}、back_pages={manifest.get('back_pages')!r}），"
        f"代码材料文件名已按 Markdown 主名 {md_name} 推导为「{segment}」"
    )
    return f"{safe_name}-代码({segment or '全部'}).docx"


def resolve_code_specs(draft_dir: Path, safe_name: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Return [(markdown 文件名, docx 文件名)] plus any warnings.

    以 草稿/代码提取清单.json 的 outputs 字段为准，使抽取环节的降级命名
    （例如 代码-前21页+后21页.md）同样能生成正式 Word；清单缺失或 outputs
    不可用时回退至 CODE_SPEC_FALLBACK，并明确追加警告，避免代码材料静默缺失。
    """
    warnings: list[str] = []
    manifest_path = draft_dir / "代码提取清单.json"
    manifest: dict[str, Any] = {}
    if not manifest_path.exists():
        warnings.append(
            "缺少 草稿/代码提取清单.json，代码材料已回退至固定文件名映射"
            f"（{'、'.join(md for md, _ in CODE_SPEC_FALLBACK)}），"
            "如抽取环节输出的是降级文件名，须重新运行 extract_code_material.py 生成清单"
        )
    else:
        try:
            loaded = read_json(manifest_path)
            manifest = loaded if isinstance(loaded, dict) else {}
            if not isinstance(loaded, dict):
                warnings.append("草稿/代码提取清单.json 的顶层不是对象，代码材料已回退至固定文件名映射")
        except Exception as exc:
            warnings.append(f"草稿/代码提取清单.json 无法解析（{exc}），代码材料已回退至固定文件名映射")

    raw_outputs = manifest.get("outputs")
    outputs = (
        [name.strip() for name in raw_outputs if isinstance(name, str) and name.strip()]
        if isinstance(raw_outputs, list)
        else []
    )
    if not outputs:
        if manifest:
            warnings.append(
                "草稿/代码提取清单.json 未记录可用的 outputs 字段，代码材料已回退至固定文件名映射"
            )
        return [(md_name, f"{safe_name}{suffix}") for md_name, suffix in CODE_SPEC_FALLBACK], warnings

    specs = [(md_name, code_docx_name(safe_name, md_name, manifest, warnings)) for md_name in outputs]

    # 页数未精确对齐时必须在生成报告中留痕：此时代码材料不足 30+30 共 60 页，
    # 申请表「页数」字段须按实际渲染页数填写，否则最终校验会判页数不一致。
    if manifest.get("pagination_exact") is False:
        rendered = manifest.get("rendered_pages")
        warnings.append(
            f"代码材料页数未精确对齐：清单记录实际渲染前 {manifest.get('front_pages')} 页 + 后 "
            f"{manifest.get('back_pages')} 页，共 {rendered} 页，未达到 30+30 共 60 页。"
            f"申请表「页数」字段须按 {rendered} 填写；如须精确 60 页，"
            "应在 草稿/代码文件选择.json 中增删文件后重新运行 extract_code_material.py"
        )
    pagination_warning = manifest.get("pagination_warning")
    if isinstance(pagination_warning, str) and pagination_warning.strip():
        warnings.append(f"代码抽取环节的分页提示：{pagination_warning.strip()}")

    return specs, warnings


def build_all(workdir: Path, software_name: str, version: str) -> dict[str, Any]:
    workdir = ensure_dir(workdir)
    draft_dir = workdir / "草稿"
    final_dir = ensure_dir(workdir / "正式资料")
    app_name = application_software_name(draft_dir)
    app_version = application_version(draft_dir)
    final_software_name = app_name or software_name
    final_version = app_version or version
    safe_name = safe_filename(final_software_name)
    outputs: list[Path] = []
    warnings: list[str] = []
    if app_name and app_name != software_name:
        warnings.append(f"命令参数软件名称为 {software_name}，正式资料已按申请表信息软件名称 {app_name} 生成")
    if app_version and app_version != version:
        warnings.append(f"命令参数版本号为 {version}，正式资料已按申请表信息版本号 {app_version} 生成")
    screenshot_confirmation = read_json_if_exists(workdir / "截图方式确认.json")
    screenshot_method = screenshot_confirmation.get("screenshot_method")
    screenshot_manifest = workdir / "截图/截图清单.json"
    if screenshot_method == "skip":
        warnings.append("用户选择暂不截图，操作手册已保留截图预留位置")
    elif screenshot_method and not screenshot_manifest.exists():
        warnings.append("操作手册截图未生成或未插入，操作手册应保留截图预留位置")
    elif screenshot_manifest.exists():
        screenshots = read_json_if_exists(screenshot_manifest).get("screenshots") or []
        if not screenshots:
            warnings.append("操作手册截图清单为空，操作手册应保留截图预留位置")

    app_docx, app_warnings = write_application_docx(draft_dir, final_dir)
    if app_docx:
        outputs.append(app_docx)
    warnings.extend(app_warnings)

    code_specs, code_spec_warnings = resolve_code_specs(draft_dir, safe_name)
    warnings.extend(code_spec_warnings)
    code_outputs: list[Path] = []
    missing_code_md: list[str] = []
    for md_name, docx_name in code_specs:
        md_path = draft_dir / md_name
        if md_path.exists():
            out_path = final_dir / docx_name
            build_code_docx(md_path, out_path, final_software_name, final_version)
            outputs.append(out_path)
            code_outputs.append(out_path)
        else:
            missing_code_md.append(md_name)
    if not code_outputs:
        warnings.append(
            "未生成任何代码鉴别材料 Word：以下 Markdown 源在 草稿/ 下均不存在（"
            + "、".join(missing_code_md or [md for md, _ in code_specs])
            + "）。须先运行 extract_code_material.py 生成代码材料 Markdown 后重新生成正式资料"
        )
    elif missing_code_md:
        warnings.append(
            "部分代码材料 Markdown 缺失，对应 Word 未生成：" + "、".join(missing_code_md)
        )

    manual_md = draft_dir / "操作手册.md"
    if manual_md.exists():
        manual_out = final_dir / f"{safe_name}_操作手册.docx"
        manual_source = manual_md
        tmp_manual: Path | None = None
        if app_name and app_name != software_name:
            text = manual_md.read_text(encoding="utf-8").replace(software_name, app_name)
            with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as tmp:
                tmp.write(text)
                tmp_manual = Path(tmp.name)
            manual_source = tmp_manual
        try:
            build_manual_docx(manual_source, manual_out, draft_dir, final_software_name, final_version)
        finally:
            if tmp_manual:
                tmp_manual.unlink(missing_ok=True)
        outputs.append(manual_out)
    else:
        warnings.append("缺少草稿/操作手册.md")

    report = write_report(final_dir, outputs, warnings, [])
    return {"outputs": [str(p) for p in outputs], "warnings": warnings, "report": str(report)}


def write_report(workdir: Path, outputs: list[Path], warnings: list[str], notes: list[str]) -> Path:
    report = workdir / "生成报告.md"
    lines = ["# 生成报告", "", "## 输出文件", ""]
    for path in outputs:
        size = path.stat().st_size if path.exists() else 0
        lines.append(f"- `{path.name}` ({size} bytes)")
    lines.extend(["", "## 警告", ""])
    if warnings:
        lines.extend(f"- {warning}" for warning in warnings)
    else:
        lines.append("- 无")
    lines.extend(["", "## DOCX 校验", ""])
    if notes:
        lines.extend(notes)
    else:
        lines.append("- 已跳过预览校验")
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default="软件著作权申请资料")
    parser.add_argument("--software-name", required=True)
    parser.add_argument("--version", default="V1.0")
    parser.add_argument(
        "--no-fit-pages",
        action="store_true",
        help="跳过代码材料 DOCX 的 Word 实际页数检测与超限自动适配",
    )
    args = parser.parse_args()

    workdir = Path(args.workdir)
    issues = confirmation_issues(workdir)
    if issues:
        print("STOP_FOR_USER")
        print("NEXT_ACTION: 正式 Word 生成前须完成以下确认：")
        for issue in issues:
            print(f"- {issue}")
        raise SystemExit(2)

    result = build_all(workdir, args.software_name, args.version)

    # 代码材料的页数由中间 Markdown 决定，但 Word 会对长行折行并自动增页，
    # 使 DOCX 实际页数与 PDF/申请表不一致。生成后直接用 Word 检测并按需适配，
    # 不再要求用户人工确认页数。检测不到 Word 时只提示、不阻断。
    if not args.no_fit_pages:
        from fit_code_docx_pages import fit_code_docx_pages

        final_dir = workdir / "正式资料"
        code_docx = next(iter(sorted(final_dir.glob("*-代码(*).docx"))), None)
        if code_docx is not None:
            fit_result = fit_code_docx_pages(code_docx)
            report_path = Path(result["report"])
            with report_path.open("a", encoding="utf-8") as fh:
                fh.write("\n## 代码材料 Word 页数适配\n\n")
                fh.write(f"- 文档：{code_docx.name}\n")
                fh.write(f"- 初始页数：{fit_result['initial_pages']}\n")
                fh.write(f"- 最终页数：{fit_result['final_pages']}\n")
                fh.write(f"- 采用方案：{fit_result['plan']}\n")
                fh.write(f"- 说明：{fit_result['note']}\n")
            print(f"Code DOCX page fit: {fit_result['note']}")
        else:
            print("提示：未找到代码材料 DOCX，跳过页数适配")

    print(f"OK final materials: {Path(args.workdir) / '正式资料'}")
    for output in result["outputs"]:
        print(output)
    if result["warnings"]:
        print("Warnings:")
        for warning in result["warnings"]:
            print(f"- {warning}")
    print(f"Report: {result['report']}")


if __name__ == "__main__":
    main()
