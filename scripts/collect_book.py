#!/usr/bin/env python3
"""Assemble and deploy the book artifacts into the website.

管线：Quarto book HTML（book/_book）→ merge_book.py 合并为单文件书
→ Chrome 无头打印 PDF → pandoc 转 EPUB → 全部归档为
_site/downloads/r4ds-2027-book.*（html / pdf / epub）。

PDF/EPUB 任一失败不阻断网站部署，但三者全缺视为失败。

用法：python3 scripts/collect_book.py [--check]
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book" / "_book"
OUT = ROOT / "_site" / "downloads"
HTML = OUT / "r4ds-2027-book.html"
PDF = OUT / "r4ds-2027-book.pdf"
EPUB = OUT / "r4ds-2027-book.epub"

BOOK_META = {
    "title": "R语言数据分析：概念解构与实例驱动的生物医学数据分析",
    "author": "王诗翔 · 中南大学生物医学信息系",
}


def chrome_binary() -> str | None:
    for cand in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium-browser",
        "/usr/bin/chromium",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]:
        if Path(cand).exists():
            return cand
    if shutil.which("google-chrome") or shutil.which("chromium"):
        return shutil.which("google-chrome") or shutil.which("chromium")
    return None


def make_pdf() -> bool:
    chrome = chrome_binary()
    if chrome is None:
        print("collect_book: chrome not found — PDF skipped", file=sys.stderr)
        return False
    # 字体与脚本就绪需要一点时间；virtual-time-budget 让渲染稳定后打印
    cmd = [
        chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--virtual-time-budget=30000", "--print-to-pdf-no-header",
        f"--print-to-pdf={PDF}", HTML.resolve().as_uri(),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or not PDF.exists():
        print(f"collect_book: chrome PDF failed: {r.stderr[-300:]}", file=sys.stderr)
        return False
    return True


def make_epub() -> bool:
    if shutil.which("pandoc") is None:
        print("collect_book: pandoc not found — EPUB skipped", file=sys.stderr)
        return False
    cmd = [
        "pandoc", str(HTML), "--to", "epub", f"--output={EPUB}",
        "--resource-path", f"{BOOK}:{BOOK / 'chapters'}:{OUT}",
        "--metadata", f"title={BOOK_META['title']}",
        "--metadata", f"author={BOOK_META['author']}",
        "--metadata", "lang=zh-Hans",
        "--split-level=1",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, timeout=300)
    if r.returncode != 0 or not EPUB.exists():
        print(f"collect_book: pandoc EPUB failed: {r.stderr[-300:]}", file=sys.stderr)
        return False
    return True


def main() -> int:
    if "--check" in sys.argv:
        missing = [p.name for p in (PDF, EPUB) if not p.exists()]
        if not HTML.exists() or len(missing) == 2:
            print(f"collect_book: artifacts missing (pdf/epub absent: {missing})",
                  file=sys.stderr)
            return 1
        print("collect_book: OK (book deployed)")
        return 0

    if not (BOOK / "index.html").exists():
        print("collect_book: book/_book not rendered — run `make book` first",
              file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)

    r1 = subprocess.run([sys.executable, str(ROOT / "scripts" / "merge_book.py")],
                        capture_output=True, text=True)
    print(r1.stdout.strip() or r1.stderr.strip())
    if r1.returncode != 0 or not HTML.exists():
        return 1

    results = {"pdf": make_pdf(), "epub": make_epub()}
    print(f"collect_book: html ✓, "
          f"pdf {'✓' if results['pdf'] else '✗'}, "
          f"epub {'✓' if results['epub'] else '✗'}")
    if not any(results.values()):
        print("collect_book: neither PDF nor EPUB produced", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
