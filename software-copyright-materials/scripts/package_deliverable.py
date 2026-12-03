#!/usr/bin/env python3
"""Package the complete source code, and build an executable when a builder is available.

Why this step exists: 版权中心不要求提交源码包或可执行程序，但一次登记完成后，用户
手上往往只剩三份鉴别材料，原始工程散落在临时目录里，日后维权或版本迭代时无从取证。
本脚本把「完整源码」固化为一份可交付的压缩包；**默认只打包源码**，不生成可执行程序。
只有显式传入 --with-exe 时，才在具备可用打包工具链的情况下额外尝试产出可执行程序。

两条产出线的定位不同，不得混为一谈：

- 完整源码压缩包是**必需产出**。它只做挑拣与归档，不依赖任何构建工具，因此不存在
  「工具链缺失」这一失败理由。
- 可执行程序是**可选产出**，默认关闭。构建需要项目自身的依赖与打包工具（jpackage、
  PyInstaller、electron-builder、Tauri），任一环节不具备即如实报告原因并跳过，绝不伪造产物。
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any

from common import (
    EXCLUDE_DIRS,
    count_text_lines,
    ensure_dir,
    looks_binary,
    read_application_text,
    read_json,
    safe_filename,
)

PACKAGE_DIR_NAME = "程序源码"
MANIFEST_JSON = "打包报告.json"
MANIFEST_MD = "打包报告.md"

# 除 common.EXCLUDE_DIRS 之外的额外排除项。
# 前一组是依赖与缓存目录，体积大且可复现；后一组是本 skill 自己的输出目录。
EXTRA_EXCLUDE_DIRS = {
    "venv",
    "env",
    "logs",
    "log",
    "tmp",
    "temp",
    "cache",
    "out",
    "release",
    "__pypackages__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".turbo",
    ".parcel-cache",
    "tests",
    "__tests__",
    "程序源码",
    # AI 助手的工作区目录：内含会话日志与备忘，与源码无关，不应随源码包分发
    ".workbuddy",
}

# 构建产物与二进制中间件：源码包不应包含它们，否则同一份源码会因产物版本不同而不可复现。
ARTIFACT_EXTS = {
    ".exe",
    ".dll",
    ".so",
    ".dylib",
    ".class",
    ".pyc",
    ".pyo",
    ".o",
    ".obj",
    ".a",
    ".lib",
    ".jar",
    ".war",
    ".pdb",
    ".map",
    ".msi",
    ".dmg",
    ".pkg",
    ".apk",
    ".ipa",
    ".vsix",
}

# 凭据类文件一律不纳入源码包：软著材料会分发给代理机构与审核员，
# 目录里带着 API Key 或私钥属于安全事故，而不是「完整」的体现。
SECRET_FILE_NAMES = {
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    ".npmrc",
    ".pypirc",
    ".netrc",
    ".git-credentials",
}
SECRET_FILE_SUFFIXES = {".pem", ".key", ".pfx", ".p12", ".jks", ".keystore"}
SECRET_FILE_ALLOWLIST = {".env.example", ".env.sample", ".env.template", ".env.dist"}

# 运行时数据与日志：SQLite 数据文件由应用首次启动自动生成，日志每次运行都不同，
# 纳入源码包既无法复现，也可能夹带用户数据。
RUNTIME_DATA_EXTS = {".db", ".sqlite", ".sqlite3", ".log"}

# 过程文档与凭据模板：源码包的用途是「日后可重新编译运行」，这些文件不是运行必需。
# `.env.example` 虽不含真实凭据，但按打包规范同样不纳入，避免使用者误以为需要照抄。
NON_RUNTIME_FILE_NAMES = {
    "readme",
    "readme.md",
    "readme.txt",
    ".env.example",
    ".env.sample",
    ".env.template",
    ".env.dist",
}

# 测试代码：测试文件不参与软件功能实现，也不应计入源码交付包。
TEST_FILE_PATTERNS = (
    "test_*.py",
    "*_test.py",
    "*_test.go",
    "*.test.js",
    "*.test.jsx",
    "*.test.ts",
    "*.test.tsx",
    "*.spec.js",
    "*.spec.jsx",
    "*.spec.ts",
    "*.spec.tsx",
)

# 压缩包复验时禁止出现的目录名。以路径段匹配，避免把 `contest/` 一类正常目录误判。
FORBIDDEN_ARCHIVE_DIRS = {
    "node_modules",
    "__pycache__",
    ".git",
    ".venv",
    "venv",
    "dist",
    "build",
    "target",
    "tests",
    "__tests__",
}


def is_secret_file(path: Path) -> bool:
    name = path.name.lower()
    if name in SECRET_FILE_ALLOWLIST:
        return False
    if name in SECRET_FILE_NAMES:
        return True
    if name.startswith(".env."):
        return True
    return path.suffix.lower() in SECRET_FILE_SUFFIXES


def relative_posix(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


# ---------------------------------------------------------------------------
# 源码收集


def collect_sources(
    project: Path, max_file_bytes: int
) -> tuple[list[tuple[Path, str]], dict[str, int]]:
    """Return ([(absolute_path, archive_relative_path)], skip_stats).

    采用显式白名单式遍历而非复用 common.iter_project_files：源码包要求尽可能完整，
    锁文件（package-lock.json 等）与隐藏配置文件恰恰是复现构建所必需，而
    iter_project_files 会剔除它们，故另写一套更宽松的规则。
    """
    project = project.resolve()
    files: list[tuple[Path, str]] = []
    skipped = {
        "目录": 0,
        "凭据/私钥": 0,
        "构建产物": 0,
        "运行时数据": 0,
        "过程文档/测试": 0,
        "超过体积上限": 0,
        "Office 临时文件": 0,
    }

    for root, dirs, names in os.walk(project):
        root_path = Path(root)
        keep_dirs: list[str] = []
        for dirname in sorted(dirs):
            child = root_path / dirname
            # 只排除项目根下的 data/。业务代码中的 app/data/ 可能是源码包，
            # 不应因为目录同名而被整体剔除。
            if root_path == project and dirname.lower() == "data":
                skipped["运行时数据"] += 1
                continue
            lower_dir = dirname.lower()
            if (
                lower_dir in EXCLUDE_DIRS
                or lower_dir in EXTRA_EXCLUDE_DIRS
                or lower_dir.startswith(".git")
                or lower_dir in {"node_modules", "dist", "build"}
            ):
                skipped["目录"] += 1
                continue
            keep_dirs.append(dirname)
        dirs[:] = keep_dirs

        for name in sorted(names):
            path = root_path / name
            lower_name = name.lower()
            if name.startswith("~$"):
                skipped["Office 临时文件"] += 1
                continue
            if lower_name in NON_RUNTIME_FILE_NAMES:
                skipped["过程文档/测试"] += 1
                continue
            if any(fnmatch.fnmatch(lower_name, pattern) for pattern in TEST_FILE_PATTERNS):
                skipped["过程文档/测试"] += 1
                continue
            if path.suffix.lower() in RUNTIME_DATA_EXTS:
                skipped["运行时数据"] += 1
                continue
            if is_secret_file(path):
                skipped["凭据/私钥"] += 1
                continue
            if path.suffix.lower() in ARTIFACT_EXTS:
                skipped["构建产物"] += 1
                continue
            try:
                if path.stat().st_size > max_file_bytes:
                    skipped["超过体积上限"] += 1
                    continue
            except OSError:
                continue
            files.append((path, relative_posix(path, project)))
    return files, skipped


def extension_stats(files: list[tuple[Path, str]], project: Path) -> list[tuple[str, int, int]]:
    stats: dict[str, list[int]] = {}
    for path, _ in files:
        ext = path.suffix.lower() or "（无扩展名）"
        entry = stats.setdefault(ext, [0, 0])
        entry[0] += 1
        try:
            entry[1] += path.stat().st_size
        except OSError:
            pass
    rows = [(ext, count, size) for ext, (count, size) in stats.items()]
    rows.sort(key=lambda row: (-row[2], row[0]))
    return rows


def file_line_rows(
    files: list[tuple[Path, str]], project: Path
) -> tuple[list[tuple[str, str, int]], int]:
    """Return ([(rel_path, 行数文本, 字节数)], 文本文件总行数)。"""
    rows: list[tuple[str, str, int]] = []
    total_lines = 0
    for path, archive_rel in files:
        try:
            size = path.stat().st_size
        except OSError:
            continue
        lines_text = "-"
        if not looks_binary(path):
            try:
                count = count_text_lines(path)
            except Exception:
                count = None
            if count is not None:
                lines_text = str(count)
                total_lines += count
        rows.append((archive_rel, lines_text, size))
    return rows, total_lines


# ---------------------------------------------------------------------------
# 压缩包


def build_source_zip(
    project: Path, files: list[tuple[Path, str]], zip_path: Path, software_name: str, version: str
) -> int:
    """Write the archive and return the number of entries actually added."""
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    if zip_path.exists():
        zip_path.unlink()
    root_prefix = safe_filename(software_name) + "/"
    readme = (
        f"# {software_name} {version} 完整源码\n\n"
        "本压缩包为软件著作权登记配套的完整源码归档，内容取自项目工作目录，\n"
        "已排除依赖目录、构建产物、缓存与凭据文件。\n\n"
        "被排除的内容可按项目自带的依赖清单恢复（如 package-lock.json、requirements.txt），\n"
        "被排除的凭据文件须由权利人自行保管，不在归档范围内。\n"
    )
    added = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr(root_prefix + "源码归档说明.md", readme)
        added += 1
        for source, archive_rel in files:
            try:
                zf.write(source, root_prefix + archive_rel)
                added += 1
            except OSError:
                continue
    return added


def verify_source_zip(zip_path: Path) -> tuple[bool, str]:
    """Re-open the archive and check that it is usable and free of excluded content.

    打包脚本自己写出的 ZIP 也要复验：压缩过程中断、文件被占用跳过、暂存目录混入
    依赖或凭据，都不会让 `zipfile.write` 主动报错，却会让交付包不可用或夹带不该发的文件。
    """
    if not zip_path.is_file() or zip_path.stat().st_size <= 0:
        return False, "压缩包不存在或为空"
    try:
        with zipfile.ZipFile(zip_path) as zf:
            names = zf.namelist()
            bad_member = zf.testzip()
    except Exception as exc:
        return False, f"无法重新打开压缩包：{exc}"
    if bad_member:
        return False, f"压缩包内文件校验失败：{bad_member}"
    if len(names) <= 1:
        return False, "压缩包只有说明文件，未收录任何源码"
    for name in names:
        parts = name.replace("\\", "/").split("/")
        if any(part in FORBIDDEN_ARCHIVE_DIRS for part in parts):
            return False, f"压缩包混入应排除的目录：{name}"
        entry = Path(name)
        if entry.name.lower() in NON_RUNTIME_FILE_NAMES:
            return False, f"压缩包混入过程文档：{name}"
        if is_secret_file(entry):
            return False, f"压缩包混入凭据文件：{name}"
        if entry.suffix.lower() in RUNTIME_DATA_EXTS:
            return False, f"压缩包混入运行时数据：{name}"
    return True, f"{len(names)} 个条目"


# ---------------------------------------------------------------------------
# 可执行程序


def python_entry_point(project: Path, analysis: dict[str, Any]) -> Path | None:
    for candidate in ("main.py", "app.py", "run.py", "manage.py", "cli.py", "start.py"):
        path = project / candidate
        if path.is_file():
            return path
    entries = analysis.get("entry_files") or analysis.get("entries") or []
    for entry in entries:
        if isinstance(entry, str) and entry.endswith(".py"):
            path = project / entry
            if path.is_file():
                return path
    return None


def pyinstaller_available(python_exe: str) -> tuple[bool, str]:
    try:
        proc = subprocess.run(
            [python_exe, "-m", "PyInstaller", "--version"],
            capture_output=True,
            text=True,
            timeout=120,
        )
    except Exception as exc:  # pragma: no cover - 环境相关
        return False, f"调用 PyInstaller 失败：{exc}"
    if proc.returncode == 0:
        return True, (proc.stdout or "").strip()
    return False, "未安装 PyInstaller（pip install pyinstaller）"


def detect_exe_plan(project: Path, analysis: dict[str, Any]) -> dict[str, Any]:
    """Return {kind, command, cwd, artifact_globs, note}; kind 为 None 表示不可构建。"""
    if os.name != "nt":
        return {
            "kind": None,
            "reason": "当前平台不是 Windows，本机无法产出 .exe。完整源码包已生成，可在 Windows 上按项目自身方式打包。",
        }

    package_json = project / "package.json"
    if package_json.is_file():
        try:
            data = read_json(package_json)
        except Exception:
            data = {}
        deps: dict[str, Any] = {}
        deps.update(data.get("dependencies") or {})
        deps.update(data.get("devDependencies") or {})
        scripts: dict[str, Any] = data.get("scripts") or {}
        node_modules = project / "node_modules"
        if (project / "src-tauri").is_dir() and any(name.startswith("tauri") for name in scripts):
            script = "tauri:build" if "tauri:build" in scripts else "build"
            if not node_modules.is_dir():
                return {"kind": None, "reason": "Tauri 工程缺少 node_modules，须先安装依赖（npm install）后才能打包。"}
            return {
                "kind": "tauri",
                "command": ["npm", "run", script],
                "cwd": project,
                "artifact_globs": ["src-tauri/target/release/*.exe"],
                "note": f"npm run {script}",
            }
        if "electron" in deps or "electron-builder" in deps:
            for script in ("dist", "build:win", "make", "package", "build"):
                if script in scripts:
                    if not node_modules.is_dir():
                        return {
                            "kind": None,
                            "reason": "Electron 工程缺少 node_modules，须先安装依赖（npm install）后才能打包。",
                        }
                    return {
                        "kind": "electron-builder",
                        "command": ["npm", "run", script],
                        "cwd": project,
                        "artifact_globs": ["dist/*.exe", "release/*.exe", "dist_electron/*.exe", "out/*.exe"],
                        "note": f"npm run {script}",
                    }

    entry = python_entry_point(project, analysis)
    if entry is not None:
        ok, info = pyinstaller_available(sys.executable)
        if not ok:
            return {"kind": None, "reason": f"Python 入口 {entry.name} 已找到，但{info}。"}
        return {
            "kind": "pyinstaller",
            "command": [
                sys.executable,
                "-m",
                "PyInstaller",
                "--onefile",
                "--noconfirm",
                "--name",
                "app",
                str(entry),
            ],
            "cwd": project,
            "artifact_globs": ["dist/*.exe"],
            "note": f"PyInstaller {info} 打包 {entry.name}",
        }

    return {
        "kind": None,
        "reason": "未识别到受支持的打包方式（PyInstaller / electron-builder / Tauri），完整源码包已生成。",
    }


def run_exe_build(
    plan: dict[str, Any], package_dir: Path, safe_name: str, timeout_s: int
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "requested": True,
        "built": False,
        "kind": plan.get("kind"),
        "command": " ".join(plan.get("command") or []),
        "note": plan.get("note"),
        "reason": plan.get("reason"),
        "path": None,
        "log": None,
        "duration_s": 0,
    }
    if plan.get("kind") is None:
        return result

    log_path = package_dir / f"构建日志-{plan['kind']}.log"
    started = time.time()
    try:
        proc = subprocess.run(
            plan["command"],
            cwd=str(plan["cwd"]),
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
        output = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
        return_code = proc.returncode
    except subprocess.TimeoutExpired as exc:
        output = f"构建超时（{timeout_s} 秒）\n{exc}"
        return_code = -1
    except FileNotFoundError as exc:
        output = f"命令不存在：{exc}"
        return_code = -1
    result["duration_s"] = round(time.time() - started, 1)
    log_path.write_text(output, encoding="utf-8", errors="replace")
    result["log"] = str(log_path)

    artifacts: list[Path] = []
    for pattern in plan.get("artifact_globs") or []:
        artifacts.extend(p for p in plan["cwd"].glob(pattern) if p.is_file())
    if artifacts:
        newest = max(artifacts, key=lambda p: p.stat().st_mtime)
        target = package_dir / f"{safe_name}.exe"
        shutil.copy2(newest, target)
        result.update(
            {
                "built": True,
                "path": str(target),
                "reason": None,
                "source": str(newest),
                "size_bytes": target.stat().st_size,
            }
        )
        return result

    if return_code != 0:
        result["reason"] = f"构建命令退出码为 {return_code}，详见构建日志。"
    else:
        result["reason"] = "构建命令已执行，但未在预期输出目录找到 .exe 产物，详见构建日志。"
    return result


def register_prebuilt_exe(source: Path, package_dir: Path, safe_name: str) -> dict[str, Any]:
    """Register an already-built .exe or portable directory without rebuilding it.

    上游主流程按项目技术栈自行构建（jpackage、go build、dotnet publish 等），
    本脚本的自动探测只覆盖 PyInstaller / electron-builder / Tauri。用 `--exe-path`
    把主流程的产物登记进来，打包报告才不会把已交付的程序写成「未生成」。
    """
    result: dict[str, Any] = {
        "requested": True,
        "built": False,
        "kind": "prebuilt",
        "command": None,
        "note": "登记上游主流程已构建的产物",
        "reason": None,
        "path": None,
        "source": str(source),
        "log": None,
        "duration_s": 0,
    }
    if not source.exists():
        result["reason"] = f"指定的可执行程序不存在：{source}"
        return result

    if source.is_dir():
        target = package_dir / f"{safe_name}-程序"
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)
        exe_files = sorted(target.rglob("*.exe"))
        size = sum(path.stat().st_size for path in target.rglob("*") if path.is_file())
        result.update({"path": str(target), "size_bytes": size})
        if exe_files:
            result["built"] = True
        else:
            result["reason"] = "目录已复制，但其中未找到 .exe，不能视为已生成双击程序。"
        return result

    if source.suffix.lower() != ".exe":
        result["reason"] = f"仅接受 .exe 文件或免安装目录，当前为：{source.name}"
        return result
    target = package_dir / f"{safe_name}.exe"
    shutil.copy2(source, target)
    result.update(
        {
            "built": True,
            "path": str(target),
            "size_bytes": target.stat().st_size,
        }
    )
    return result


# ---------------------------------------------------------------------------
# 报告


def software_identity(workdir: Path, cli_name: str, cli_version: str) -> tuple[str, str]:
    app_docx = workdir / "正式资料" / "申请表信息.docx"
    legacy_txt = workdir / "正式资料" / "申请表信息.txt"
    name, version = "", ""
    for path in (app_docx, legacy_txt):
        if not path.exists():
            continue
        for line in read_application_text(path).splitlines():
            line = line.strip()
            if line.startswith("➤软件全称："):
                name = line[len("➤软件全称：") :].strip()
            elif line.startswith("➤版本号："):
                version = line[len("➤版本号：") :].strip()
        if name:
            break
    name = name if name and "待用户确认" not in name else cli_name
    version = version if version and "待用户确认" not in version else cli_version
    return name or cli_name, version or cli_version


def write_manifest_md(
    path: Path,
    info: dict[str, Any],
    ext_rows: list[tuple[str, int, int]],
    file_rows: list[tuple[str, str, int]],
) -> None:
    lines = [
        "# 程序源码与可执行程序打包报告",
        "",
        "## 概况",
        "",
        "| 项目 | 内容 |",
        "| --- | --- |",
        f"| 软件全称 | {info['software_name']} |",
        f"| 版本号 | {info['version']} |",
        f"| 源项目目录 | `{info['project']}` |",
        f"| 打包时间 | {info['generated_at']} |",
        f"| 纳入文件数 | {info['source_file_count']} |",
        f"| 压缩包条目数 | {info['source_archive_entries']}（含压缩包内的《源码归档说明.md》） |",
        f"| 压缩包复验 | 通过（{info.get('source_archive_detail') or '已校验'}） |",
        f"| 纳入体积 | {info['source_total_bytes']} 字节 |",
        f"| 文本文件总行数 | {info['text_line_total']} |",
        f"| 源码压缩包 | `{Path(info['source_archive']).name}` |",
        "",
        "## 可执行程序",
        "",
    ]
    exe = info["executable"]
    if exe.get("built"):
        lines.extend(
            [
                f"- 状态：已生成",
                f"- 打包方式：{exe.get('kind')}",
                f"- 产物：`{Path(exe['path']).name}`（{exe.get('size_bytes', 0)} 字节）",
                f"- 耗时：{exe.get('duration_s')} 秒",
                f"- 构建日志：`{Path(exe['log']).name if exe.get('log') else '无'}`",
                "",
                "可执行程序由项目自身的构建配置产出，仅供交付与自测留档；版权中心不要求提交该文件。",
            ]
        )
    else:
        lines.extend(
            [
                "- 状态：未生成",
                f"- 原因：{exe.get('reason') or '未请求生成'}",
                "",
                "完整源码包已生成，可执行程序不是本次登记的必需材料；如需 .exe，"
                "请在具备对应工具链的环境中按项目自身的打包脚本生成。",
            ]
        )

    lines.extend(
        [
            "",
            "## 排除内容",
            "",
            "以下内容未纳入源码包，理由是它们可复现、体积过大或涉及凭据：",
            "",
            "| 类别 | 数量 |",
            "| --- | --- |",
        ]
    )
    for label, count in info["skipped"].items():
        lines.append(f"| {label} | {count} |")

    lines.extend(["", "## 按扩展名统计", "", "| 扩展名 | 文件数 | 体积（字节） |", "| --- | --- | --- |"])
    for ext, count, size in ext_rows:
        lines.append(f"| {ext} | {count} | {size} |")

    lines.extend(["", "## 文件清单", "", "| 文件 | 行数 | 字节 |", "| --- | --- | --- |"])
    limit = 2000
    for rel_path, line_text, size in file_rows[:limit]:
        lines.append(f"| {rel_path} | {line_text} | {size} |")
    if len(file_rows) > limit:
        lines.extend(["", f"另有 {len(file_rows) - limit} 个文件未在清单中逐条列出，实际数量以压缩包内条目为准。"])

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def append_generation_report(workdir: Path, info: dict[str, Any]) -> None:
    report = workdir / "正式资料" / "生成报告.md"
    if not report.exists():
        return
    exe = info["executable"]
    exe_line = (
        f"- `{Path(exe['path']).name}`（{exe.get('size_bytes', 0)} 字节，{exe.get('kind')}）"
        if exe.get("built")
        else f"- 未生成（{exe.get('reason')}）"
    )
    with report.open("a", encoding="utf-8") as fh:
        fh.write("\n## 程序源码与可执行程序\n\n")
        fh.write(f"- 完整源码压缩包：`{Path(info['source_archive']).name}`（{info['source_file_count']} 个文件）\n")
        fh.write(f"- 可执行程序：{exe_line}\n")
        fh.write(f"- 打包报告：`{PACKAGE_DIR_NAME}/{MANIFEST_MD}`\n")


# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description="打包软件著作权配套的完整源码与可执行程序")
    parser.add_argument("--project", required=True, help="源项目根目录")
    parser.add_argument("--workdir", default="软件著作权申请资料", help="skill 输出目录")
    parser.add_argument("--analysis", default=None, help="analysis/project.json，用于识别入口文件")
    parser.add_argument("--software-name", default="", help="软件全称（缺省时读正式资料申请表信息）")
    parser.add_argument("--version", default="V1.0", help="版本号")
    parser.add_argument("--max-file-mb", type=int, default=20, help="单个文件纳入上限（MB）")
    parser.add_argument("--no-exe", action="store_true", help="兼容保留：默认即只打包源码；不得与 --with-exe / --exe-path 同用")
    parser.add_argument("--with-exe", action="store_true", help="显式要求脚本尝试自动构建可执行程序（默认不构建）")
    parser.add_argument(
        "--exe-path",
        default="",
        help="已构建的 .exe 文件或免安装目录；提供时复制并登记进打包报告，不再自动构建",
    )
    parser.add_argument("--exe-timeout", type=int, default=1800, help="可执行程序构建超时（秒）")
    args = parser.parse_args()

    if args.no_exe and (args.with_exe or args.exe_path):
        print("错误：--no-exe 不能与 --with-exe 或 --exe-path 同时使用。", file=sys.stderr)
        return 2

    project = Path(args.project).resolve()
    workdir = Path(args.workdir)
    if not project.is_dir():
        print(f"错误：项目目录不存在：{project}", file=sys.stderr)
        return 1

    analysis: dict[str, Any] = {}
    if args.analysis:
        analysis_path = Path(args.analysis)
        if analysis_path.exists():
            try:
                analysis = read_json(analysis_path)
            except Exception:
                analysis = {}

    software_name, version = software_identity(workdir, args.software_name or project.name, args.version)
    safe_name = safe_filename(software_name)
    package_dir = ensure_dir(workdir / "正式资料" / PACKAGE_DIR_NAME)

    files, skipped = collect_sources(project, args.max_file_mb * 1024 * 1024)
    if not files:
        print(f"错误：在 {project} 未收集到任何源码文件，源码包不予生成。", file=sys.stderr)
        return 1

    zip_path = package_dir / f"{safe_name}-完整源码.zip"
    entry_count = build_source_zip(project, files, zip_path, software_name, version)
    zip_ok, zip_detail = verify_source_zip(zip_path)
    if not zip_ok:
        print(f"错误：源码压缩包校验失败：{zip_detail}", file=sys.stderr)
        return 1

    ext_rows = extension_stats(files, project)
    file_rows, text_lines = file_line_rows(files, project)
    total_bytes = sum(row[2] for row in file_rows)

    exe_info: dict[str, Any]
    if args.exe_path:
        exe_info = register_prebuilt_exe(Path(args.exe_path).resolve(), package_dir, safe_name)
    elif args.with_exe:
        plan = detect_exe_plan(project, analysis)
        exe_info = run_exe_build(plan, package_dir, safe_name, args.exe_timeout)
    else:
        exe_info = {
            "requested": False,
            "built": False,
            "kind": None,
            "reason": "按规则只打包源码，不生成可执行程序（已产出程序请用 --exe-path 登记）",
        }

    info = {
        "software_name": software_name,
        "version": version,
        "project": str(project),
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_archive": str(zip_path),
        "source_archive_bytes": zip_path.stat().st_size,
        "source_archive_verified": True,
        "source_archive_detail": zip_detail,
        "source_file_count": len(files),
        "source_archive_entries": entry_count,
        "source_total_bytes": total_bytes,
        "text_line_total": text_lines,
        "skipped": skipped,
        "executable": exe_info,
    }
    (package_dir / MANIFEST_JSON).write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    write_manifest_md(package_dir / MANIFEST_MD, info, ext_rows, file_rows)
    append_generation_report(workdir, info)

    print(f"OK source archive: {zip_path} ({len(files)} files / {entry_count} entries, {zip_path.stat().st_size} bytes)")
    print(f"OK archive verified: {zip_detail}")
    if exe_info.get("built"):
        print(f"OK executable: {exe_info['path']} ({exe_info['kind']})")
    else:
        print(f"SKIP executable: {exe_info.get('reason')}")
    print(f"Manifest: {package_dir / MANIFEST_MD}")
    if args.exe_path and not exe_info.get("built"):
        print(f"错误：--exe-path 登记失败：{exe_info.get('reason')}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
