#!/usr/bin/env python3
"""按已确认排版（页眉软件全称+版本；页脚「第 X 页 共 Y 页」）直出代码鉴别材料 PDF。

复用 software-copyright-materials/render_code_pdf.py 的解析、字体与绘制函数，
仅在每页底部居中追加「第 X 页 共 Y 页」页脚，正文分页、行数、字体子集嵌入与原后端一致。
"""
from __future__ import annotations

import logging
import sys
import tempfile
from pathlib import Path

import render_code_pdf as rcp

WORKDIR = Path(r"D:\Desktop\软著\12.10\米芒科技具身智能异常数据剔除与样本库管理软件\软件著作权申请资料")
FORMAL = WORKDIR / "正式资料"
CODE_DOCX = next(p for p in FORMAL.glob("*-代码(*).docx") if not p.name.startswith("~$"))
OUT_PDF = FORMAL / "米芒科技具身智能异常数据剔除与样本库管理软件-代码.pdf"


def main() -> int:
    if not rcp.FPDF_AVAILABLE:
        print("错误：fpdf2 不可用", file=sys.stderr)
        return 1

    md_path, notes = rcp.resolve_code_markdown(WORKDIR, CODE_DOCX)
    header_left = rcp.resolve_header_text(WORKDIR, CODE_DOCX)
    pages = rcp.parse_code_pages(md_path)
    if not pages:
        print(f"错误：未能从 {md_path} 解析出代码页", file=sys.stderr)
        return 1

    logging.getLogger("fontTools.subset").setLevel(logging.ERROR)
    logging.getLogger("fontTools.ttLib").setLevel(logging.ERROR)

    available = rcp.PAGE_WIDTH_PT - rcp.MARGIN_LEFT_PT - rcp.MARGIN_RIGHT_PT
    body_capacity = rcp.PAGE_HEIGHT_PT - rcp.MARGIN_TOP_PT - rcp.MARGIN_BOTTOM_PT
    max_lines = max(len(lines) for _, lines in pages)
    if max_lines * rcp.BODY_LINE_PT > body_capacity:
        print(f"错误：单页 {max_lines} 行超出正文高度", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="code-pdf-fonts-") as tmp:
        fonts = rcp.prepare_fonts(Path(tmp))

        missing: set[str] = set()
        for _, lines in pages:
            for line in lines:
                missing |= rcp.unsupported_characters(rcp.sanitize_line(line), fonts)
        missing |= rcp.unsupported_characters(rcp.sanitize_line(header_left), fonts)
        total = len(pages)
        footer_sample = f"第 1 页 共 {total} 页"
        missing |= rcp.unsupported_characters(rcp.sanitize_line(footer_sample), fonts)
        if missing:
            print(f"错误：缺字：{''.join(sorted(missing)[:20])}", file=sys.stderr)
            return 1

        from fpdf import FPDF

        pdf = FPDF(orientation="P", unit="pt", format=(rcp.PAGE_WIDTH_PT, rcp.PAGE_HEIGHT_PT))
        pdf.set_auto_page_break(False)
        pdf.set_margins(rcp.MARGIN_LEFT_PT, rcp.MARGIN_TOP_PT, rcp.MARGIN_RIGHT_PT)
        pdf.add_font("mono", "", str(fonts.mono.file))
        pdf.add_font("cjk", "", str(fonts.cjk.file))
        pdf.set_text_color(0, 0, 0)

        start_page = pages[0][0]
        header_baseline = (
            rcp.HEADER_DISTANCE_PT + rcp.HEADER_LINE_PT - rcp.HEADER_FONT_SIZE_PT * rcp.DESCENT_RATIO
        )

        for index, (_, lines) in enumerate(pages):
            pdf.add_page()
            left_runs = rcp.font_runs(rcp.sanitize_line(header_left), fonts, prefer_cjk=True)
            rcp._draw_runs(pdf, left_runs, rcp.MARGIN_LEFT_PT, header_baseline,
                           rcp.HEADER_FONT_SIZE_PT, available)

            for row, line in enumerate(lines):
                text = rcp.sanitize_line(line) if line else " "
                runs = rcp.font_runs(text, fonts)
                baseline = (
                    rcp.MARGIN_TOP_PT
                    + row * rcp.BODY_LINE_PT
                    + rcp.BODY_LINE_PT
                    - rcp.BODY_FONT_SIZE_PT * rcp.DESCENT_RATIO
                )
                rcp._draw_runs(pdf, runs, rcp.MARGIN_LEFT_PT, baseline,
                               rcp.BODY_FONT_SIZE_PT, available)

            # 页码放在页眉右侧，与操作手册版式一致
            page_label = f"第 {start_page + index} 页 共 {total} 页"
            label_runs = rcp.font_runs(page_label, fonts, prefer_cjk=True)
            label_width = rcp._line_width(pdf, label_runs, rcp.HEADER_FONT_SIZE_PT)
            label_x = rcp.PAGE_WIDTH_PT - rcp.MARGIN_RIGHT_PT - label_width
            rcp._draw_runs(pdf, label_runs, label_x, header_baseline,
                           rcp.HEADER_FONT_SIZE_PT, available)

        OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
        pdf.output(str(OUT_PDF))

    print(f"OK code pdf with footer: {OUT_PDF}")
    print(f"pages={total} start_page={start_page} header={header_left}")
    for note in notes:
        print(f"提示：{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
