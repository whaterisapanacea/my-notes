#!/usr/bin/env python3
"""Check runtime capabilities at the beginning of the workflow."""

from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from common import ensure_dir, write_json


def python_runtime() -> dict[str, Any]:
    """Report the interpreter actually running this script, not whatever is on PATH."""
    return {
        "version": platform.python_version(),
        "executable": sys.executable,
        "ok": sys.version_info >= (3, 10),
    }


def word_installed() -> bool:
    """Detect Microsoft Word without launching it."""
    if os.name == "nt":
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\WINWORD.EXE",
            ) as key:
                winreg.QueryValue(key, None)
            return True
        except OSError:
            return False
    if sys.platform == "darwin":
        return Path("/Applications/Microsoft Word.app").is_dir()
    return False


def soffice_path() -> str | None:
    """Return a usable LibreOffice binary path, or None."""
    found = shutil.which("soffice") or shutil.which("libreoffice")
    if found:
        return found
    candidates = [
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        "/opt/homebrew/bin/soffice",
        "/usr/local/bin/soffice",
        "/usr/bin/soffice",
    ]
    for candidate in candidates:
        if Path(candidate).is_file():
            return candidate
    return None


def word_drivable(pywin32_ok: bool, word_present: bool) -> bool:
    """Whether the current platform can actually drive Word to export PDF."""
    if os.name == "nt":
        return pywin32_ok and word_present
    if sys.platform == "darwin":
        return word_present and shutil.which("osascript") is not None
    return False


def command_version(command: list[str]) -> tuple[bool, str]:
    if not shutil.which(command[0]):
        return False, "not found"
    try:
        completed = subprocess.run(command, text=True, capture_output=True, timeout=20)
        output = (completed.stdout or completed.stderr).strip().splitlines()
        return completed.returncode == 0, output[0] if output else "available"
    except Exception as exc:
        return False, str(exc)


def module_available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def module_version(distribution: str) -> str:
    """Return an installed distribution's version string, or "not found"."""
    try:
        from importlib.metadata import version

        return version(distribution)
    except Exception:
        return "not found"


def check_environment(skill_dir: Path) -> dict[str, Any]:
    runtime = python_runtime()
    python_docx = module_available("docx")
    # fpdf2 只服务于代码鉴别材料的 PDF 直出路径：有它便无须 Word 与 LibreOffice
    # 即可产出代码 PDF；没有它不影响其余环节，转换时自动降级。
    fpdf_ok = module_available("fpdf")
    pywin32_ok = module_available("win32com")
    word_present = word_installed()
    word_ok = word_drivable(pywin32_ok, word_present)
    soffice = soffice_path()
    manual_pdf_ok = word_ok or bool(soffice)
    pandoc_ok, pandoc_version = command_version(["pandoc", "--version"])
    ffmpeg_ok, ffmpeg_version = command_version(["ffmpeg", "-version"])
    ffprobe_ok, ffprobe_version = command_version(["ffprobe", "-version"])

    final_docx_mode = "python-docx" if python_docx else ("pandoc" if pandoc_ok else "basic-ooxml")
    requires_user_input = (not runtime["ok"]) or (not python_docx and not pandoc_ok)
    if not runtime["ok"]:
        next_action = (
            f"当前 Python 版本为 {runtime['version']}，低于 3.10。"
            "请先安装或切换到 Python 3.10 及以上版本，再重新运行环境检查；不得在旧版本上继续生成材料。"
        )
    elif requires_user_input:
        next_action = (
            "python-docx 与 pandoc 均不可用。请在以下两项中作出选择："
            "1) 安装 python-docx（pip install python-docx）；2) 采用基础 DOCX 缺省生成方式继续。"
            "选择确定后方可进入项目分析。"
        )
    else:
        next_action = "DOCX 生成环境可用，可进入项目分析。"
        if not manual_pdf_ok:
            next_action += (
                " 当前未检测到可驱动的 Microsoft Word 或 LibreOffice，"
                "操作手册 PDF 须由用户自行导出；代码材料 PDF 仍可由 fpdf2 直出（若已安装）。"
            )
    return {
        "output_directory": "当前目录/软件著作权申请资料",
        "capabilities": {
            "markdown_drafts": True,
            "application_docx": True,
            "basic_docx": True,
            "python_docx": python_docx,
            "pandoc_preview": pandoc_ok,
            "operation_video_frames": ffmpeg_ok and ffprobe_ok,
            "code_pdf_direct": fpdf_ok,
            "python_version_ok": runtime["ok"],
            "pywin32": pywin32_ok,
            "word_installed": word_present,
            "word_available": word_ok,
            "libreoffice_available": bool(soffice),
            "manual_pdf_conversion": manual_pdf_ok,
        },
        "versions": {
            "python": runtime["version"],
            "python_executable": runtime["executable"],
            "fpdf2": module_version("fpdf2") if fpdf_ok else "not found",
            "pywin32": module_version("pywin32") if pywin32_ok else "not found",
            "microsoft_word": "installed" if word_present else "not found",
            "libreoffice": soffice or "not found",
            "pandoc": pandoc_version,
            "ffmpeg": ffmpeg_version,
            "ffprobe": ffprobe_version,
        },
        "final_docx_mode": final_docx_mode,
        "recommendation": (
            (
                "python-docx 可用，将采用 python-docx 生成符合规范的 Word 文档。"
                if python_docx
                else "python-docx 不可用，将采用 pandoc 或基础 OOXML 方式缺省生成 Word 文档。建议安装 python-docx，以获得更规范的排版控制（pip install python-docx）。"
            )
            + (
                "fpdf2 可用，代码鉴别材料的 PDF 可由中间 Markdown 直接渲染，无须 Microsoft Word 或 LibreOffice；"
                "操作手册的 PDF 仍须经 Word 或 LibreOffice 导出，因其目录页码须经渲染回填。"
                if fpdf_ok
                else "fpdf2 不可用，代码鉴别材料的 PDF 须经 Microsoft Word 或 LibreOffice 转换。"
                "建议安装 fpdf2（pip install fpdf2），此后在没有 Word 与 LibreOffice 的机器上亦可产出代码材料 PDF。"
            )
            + (
                " Microsoft Word 可驱动，操作手册 PDF 可自动导出。"
                if word_ok
                else (
                    " Microsoft Word 已安装，但缺少 pywin32，无法自动驱动；"
                    + (
                        "操作手册 PDF 将降级至 LibreOffice 导出。"
                        if soffice
                        else "操作手册 PDF 须由用户用 Word 自行打开导出，或安装 pywin32 后重试。"
                    )
                    if word_present
                    else (
                        " Microsoft Word 未安装，操作手册 PDF 将降级至 LibreOffice 导出。"
                        if soffice
                        else " Microsoft Word 与 LibreOffice 均不可用，操作手册 PDF 须由用户自行导出，不阻断材料生成。"
                    )
                )
            )
        ),
        "install_prompt": (
            "是否安装 python-docx。安装后文档生成更为规范；不安装亦可继续，将采用 pandoc 或基础 DOCX 方式缺省生成。"
            if not python_docx
            else "无须安装，python-docx 已可用。"
        ),
        "requires_user_input": requires_user_input,
        "confirmation_stage": "environment" if requires_user_input else None,
        "next_action": next_action,
    }


def write_markdown(path: Path, data: dict[str, Any]) -> None:
    caps = data["capabilities"]
    lines = [
        "# 软著申请资料生成环境检查",
        "",
        f"- 输出目录：`{data['output_directory']}`",
        f"- 最终 Word 模式：`{data['final_docx_mode']}`",
        "",
        "## 能力状态",
        "",
        f"- Python：{data['versions']['python']}（{data['versions']['python_executable']}）"
        f"{'，满足 3.10+' if caps['python_version_ok'] else '，低于 3.10，须先升级'}",
        f"- Markdown 草稿：{'可用' if caps['markdown_drafts'] else '不可用'}",
        f"- 申请表 Word：{'可用' if caps['application_docx'] else '不可用'}",
        f"- 基础 DOCX 生成：{'可用' if caps['basic_docx'] else '不可用'}",
        f"- python-docx：{'可用' if caps['python_docx'] else '不可用'}",
        f"- pandoc 预览：{'可用' if caps['pandoc_preview'] else '不可用'}（{data['versions']['pandoc']}）",
        f"- 操作视频抽帧（ffmpeg + ffprobe）：{'可用' if caps['operation_video_frames'] else '不可用'}（ffmpeg: {data['versions']['ffmpeg']}；ffprobe: {data['versions']['ffprobe']}）",
        f"- 代码材料 PDF 直出（fpdf2）：{'可用' if caps['code_pdf_direct'] else '不可用'}（fpdf2: {data['versions']['fpdf2']}）",
        f"- Microsoft Word：{'已安装' if caps.get('word_installed') else '未安装'}；"
        f"可驱动：{'是' if caps['word_available'] else '否'}（{data['versions']['microsoft_word']}）",
        f"- LibreOffice：{'可用' if caps['libreoffice_available'] else '不可用'}（{data['versions']['libreoffice']}）",
        f"- pywin32：{'可用' if caps['pywin32'] else '不可用'}（{data['versions']['pywin32']}）",
        f"- 操作手册 PDF 自动导出：{'可用' if caps['manual_pdf_conversion'] else '不可用'}",
        "",
        "代码鉴别材料的分页由脚本固定为每页 50 行，页数在生成时即已确定，故其 PDF 可由中间 Markdown 直接渲染。fpdf2 可用时走该路径，不可用时降级至 Microsoft Word 或 LibreOffice。操作手册不适用直出：其目录是 Word 的 TOC 域，页码须经 Word 或 LibreOffice 渲染回填。",
        "",
        "Windows 上驱动 Microsoft Word 需要同时安装 Word 与 `pywin32`；仅装 Word 而缺 `pywin32` 时，Word 一项记为不可用，转换会降级至 LibreOffice。",
        "",
        "操作视频抽帧能力仅在用户选择提供操作视频时需要。不提供视频不影响后续流程，仍可使用当前环境中任一具备浏览器操作与截图能力的工具，或由用户自行提供截图。",
        "",
        "## 建议",
        "",
        data["recommendation"],
        "",
        "## 用户选择",
        "",
        data["install_prompt"],
        "",
        "Python 版本低于 3.10 时，须先升级并重新检查，不得继续生成材料。python-docx 与 pandoc 均不可用时，须先等待用户作出选择，并记录 `environment` 确认点，方可继续。",
        "",
        "```text" if data.get("requires_user_input") else "",
        "STOP_FOR_USER" if data.get("requires_user_input") else "",
        f"NEXT_ACTION: {data['next_action']}" if data.get("requires_user_input") else "",
        "```" if data.get("requires_user_input") else "",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="软件著作权申请资料")
    args = parser.parse_args()

    skill_dir = Path(__file__).resolve().parents[1]
    out_dir = ensure_dir(Path(args.out_dir))
    data = check_environment(skill_dir)
    write_json(out_dir / "环境检查.json", data)
    write_markdown(out_dir / "环境检查.md", data)
    print(f"OK environment check: {out_dir}")
    print(f"Final DOCX mode: {data['final_docx_mode']}")
    print(data["recommendation"])
    if data.get("requires_user_input"):
        print("STOP_FOR_USER")
        print(f"NEXT_ACTION: {data['next_action']}")


if __name__ == "__main__":
    main()
