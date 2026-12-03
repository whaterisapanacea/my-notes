#!/usr/bin/env python3
"""Detect the real page count of the code-material DOCX in Word and auto-fit it.

The code material is paginated by explicit page breaks in the intermediate
Markdown (50 code lines per page).  Word, however, reflows long code lines and
may insert extra pages, so the DOCX can show 62-69 pages while the PDF and the
application form both say 60.  This module detects that with Word itself and,
when the count exceeds the threshold, applies the agreed fallback layouts in
order until the DOCX fits.  Character horizontal scaling is deliberately NOT
used: it flattens the glyphs and looks bad.

Fallback plans (all keep the Consolas glyphs untouched):

    A  baseline  size 10pt / line 13pt / margins 2.0cm   (skill default)
    B           size 10pt / line 12pt / margins 1.5cm
    C           size 10pt / line 11pt / margins 1.5cm
    D           size 10pt / line 12pt / margins 1.2cm
    E           size  9pt / line 11pt / margins 1.5cm

Plan A is the default.  A plan is only applied when Word itself reports more
than ``max_pages`` pages; once a plan fits, the loop stops.  If Word is not
available, detection is skipped with a warning instead of guessing.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

# The baseline layout comes from common.CODE_LAYOUT; the fallbacks are the
# documented, user-agreed deviations used only when the baseline overflows.
PLANS: list[tuple[str, dict[str, float]]] = [
    ("B", {"size": 10.0, "line": 12.0, "margin": 1.5}),
    ("C", {"size": 10.0, "line": 11.0, "margin": 1.5}),
    ("D", {"size": 10.0, "line": 12.0, "margin": 1.2}),
    ("E", {"size": 9.0, "line": 11.0, "margin": 1.5}),
]


def count_word_pages(docx_path: Path) -> int | None:
    """Return the real page count reported by Word, or None when unavailable."""
    if not docx_path.exists():
        return None
    system = platform.system()
    try:
        if system == "Windows":
            return _count_windows(docx_path)
        if system == "Darwin":
            return _count_macos(docx_path)
    except Exception as exc:  # noqa: BLE001 - Word may fail in many ways
        print(f"提示：无法用 Word 检测 {docx_path.name} 的页数（{exc}）", file=sys.stderr)
    return None


def _count_windows(docx_path: Path) -> int:
    """Count pages through Word COM on Windows (no pywin32 dependency needed)."""
    ps_script = r'''
param([string]$Path)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($Path, $false, $true)
  try {
    $doc.Repaginate()
    Write-Output $doc.ComputeStatistics(2)
  } finally {
    $doc.Close($false)
  }
} finally {
  $word.Quit()
}
'''
    tmp_dir = Path(tempfile.mkdtemp(prefix="scm_pages_"))
    # Word COM hangs on Chinese target paths; use an ASCII temp path.
    tmp_docx = tmp_dir / "code.docx"
    ps_file = tmp_dir / "count_pages.ps1"
    shutil.copy2(docx_path, tmp_docx)
    ps_file.write_text(ps_script, encoding="utf-8-sig")
    try:
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(ps_file),
                str(tmp_docx),
            ],
            capture_output=True,
            text=True,
            timeout=180,
        )
        text = result.stdout.strip()
        if result.returncode != 0 or not text:
            raise RuntimeError(result.stderr.strip() or "Word COM 未返回页数")
        return int(text.splitlines()[-1].strip())
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _count_macos(docx_path: Path) -> int:
    """Count pages by driving Microsoft Word through osascript on macOS."""
    script = f'''
tell application "Microsoft Word"
    set theDoc to open document POSIX file "{docx_path}"
    set thePages to count of pages of theDoc
    close theDoc saving no
    return thePages
end tell
'''
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
        timeout=180,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "osascript 未返回页数")
    return int(result.stdout.strip())


def apply_plan(docx_path: Path, plan: dict[str, float]) -> None:
    """Apply one fallback layout to the code material DOCX (body paragraphs only)."""
    from docx import Document
    from docx.enum.text import WD_LINE_SPACING
    from docx.shared import Cm, Pt

    doc = Document(docx_path)
    section = doc.sections[0]
    section.left_margin = Cm(plan["margin"])
    section.right_margin = Cm(plan["margin"])
    for paragraph in doc.paragraphs:
        pf = paragraph.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(plan["line"])
        for run in paragraph.runs:
            if run.font.size is not None:  # keep empty page-break runs alone
                run.font.size = Pt(plan["size"])
    doc.save(docx_path)


def fit_code_docx_pages(docx_path: Path, max_pages: int = 60) -> dict[str, Any]:
    """Detect the DOCX page count and auto-apply fallbacks when it overflows."""
    initial = count_word_pages(docx_path)
    result: dict[str, Any] = {
        "docx": str(docx_path),
        "initial_pages": initial,
        "final_pages": initial,
        "plan": "A",
        "note": "",
    }
    if initial is None:
        result["note"] = "本机无法调用 Word 检测页数，跳过自动适配；请在有 Word 的环境复核"
        return result
    if initial <= max_pages:
        result["note"] = f"Word 实测 {initial} 页，未超过 {max_pages} 页，保持方案 A"
        return result

    for name, plan in PLANS:
        apply_plan(docx_path, plan)
        pages = count_word_pages(docx_path)
        result["final_pages"] = pages
        result["plan"] = name
        if pages is not None and pages <= max_pages:
            result["note"] = f"方案 A 实测 {initial} 页超限，启用方案 {name} 后实测 {pages} 页"
            return result

    result["note"] = (
        f"方案 A 实测 {initial} 页超限，B/C/D/E 均未达标（末次 {result['final_pages']} 页），须人工处理"
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect and auto-fit code DOCX page count in Word")
    parser.add_argument("--docx", required=True, help="代码鉴别材料 DOCX 路径")
    parser.add_argument("--max-pages", type=int, default=60)
    parser.add_argument("--dry-run", action="store_true", help="仅检测页数，不修改文档")
    args = parser.parse_args()

    path = Path(args.docx).resolve()
    if args.dry_run:
        print(f"WORD_PAGES={count_word_pages(path)}")
        return 0
    result = fit_code_docx_pages(path, args.max_pages)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["final_pages"] is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
