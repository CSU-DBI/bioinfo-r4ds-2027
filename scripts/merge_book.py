#!/usr/bin/env python3
"""Merge Quarto book chapter HTMLs into one self-contained book document.

Quarto book 的 HTML 是分页的；印刷版（PDF）与 EPUB 需要单一文档。本脚本：
1. 按书籍顺序抽取各章 <main> 内容（剥离侧栏/导航/搜索/脚本等网页家具）；
2. 复制图片资源到 downloads/book-assets/ 并改写引用；
3. 输出 _site/downloads/r4ds-2027-book.html（自含，含封面与目录）。

用法：python3 scripts/merge_book.py
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book" / "_book"
OUT = ROOT / "_site" / "downloads"
ASSETS = OUT / "book-assets"

BOOK_TITLE = "R语言数据分析"
BOOK_SUBTITLE = "概念解构与实例驱动的生物医学数据分析"

# 章节顺序 = book/_quarto.yml 的 chapters 顺序
CHAPTER_FILES = [
    ("前言", "index.html"),
] + [
    (f"第 {n:02d} 讲", f"chapters/lecture-{n:02d}-{slug}.html")
    for n, slug in [
        (1, "r-and-rstudio"), (2, "objects-and-quarto"), (3, "import-and-dplyr"),
        (4, "tidyr-ggplot2"), (5, "eda-robust-stats"), (6, "random-variables-distributions"),
        (7, "clt-overdispersion"), (8, "estimation-hypothesis-testing"),
        (9, "t-tests-nonparametric"), (10, "multiple-testing-fdr"), (11, "power-monte-carlo"),
        (12, "matrix-algebra-design-matrix"), (13, "simple-linear-regression"),
        (14, "multiple-regression"), (15, "model-diagnostics-glm"),
        (16, "distances-standardization"), (17, "pca"), (18, "clustering"),
        (19, "bioconductor-summarizedexperiment"), (20, "design-confounding-normalization"),
        (21, "batch-effects"), (22, "bayes-empirical-bayes"),
        (23, "high-throughput-count-models"), (24, "limma-voom"), (25, "deseq2-edger"),
        (26, "genomic-ranges"), (27, "enrichment-analysis"), (28, "survival-analysis"),
        (29, "ml-foundations"), (30, "ml-validation-omics"),
        (31, "capstone-workshop"), (32, "presentations-review"),
    ]
] + [
    ("附录 A · 术语表", "glossary.html"),
    ("附录 B · 考核方式", "assessment.html"),
]

STRIP_CLASSES = {
    "session-meta", "sidebar", "toc-docked", "page-navigation", "quarto-search",
    "page-layout-sidebar", "nav-page", "topbar", "hidden", "quarto-title-tools",
}
STRIP_TAGS = {"script", "header", "nav", "footer"}


def extract_main(html_path: Path) -> tuple[str, list[str]]:
    """返回 (main 内容 HTML, 章内 H2 标题列表)；资源引用改写进 assets/。"""
    soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "html.parser")
    main = soup.find("main")
    if main is None:
        return "", []
    for tag in main.find_all(STRIP_TAGS):
        tag.decompose()
    for div in main.find_all("div"):
        cls = div.get("class") or []
        if any(c in STRIP_CLASSES for c in cls):
            div.decompose()
    # 图片与引用资源：从 _book 结构拷入 book-assets/
    for img in main.find_all("img"):
        src = img.get("src", "")
        if not src or src.startswith(("http", "data:")):
            continue
        src_file = (BOOK / html_path.parent / src).resolve()
        if src_file.exists():
            rel = f"{html_path.parent.name}/{Path(src).name}"
            dst = ASSETS / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dst)
            img["src"] = f"book-assets/{rel}"
            img["loading"] = "lazy"
    for link in main.find_all("link"):
        link.decompose()
    headings = [h.get_text(strip=True) for h in main.find_all("h2")]

    # 链接修正：讲义互链 → 书内章节锚点；书外目标（作业/指南/网站页）→ 纯文本
    lecture_ids = {
        f.name.replace(".qmd", ""): f"chapters-{f.name.replace('.qmd', '.html')}"
        for f in (ROOT / "lectures").glob("lecture-*.qmd")
    }
    for a in main.find_all("a"):
        href = a.get("href", "")
        if href.startswith("#") or href.startswith("http"):
            continue
        stem = Path(href).name.replace(".html", "").replace(".qmd", "")
        if stem in lecture_ids:
            a["href"] = f"#{lecture_ids[stem]}"
        else:
            a.replace_with(*a.contents)  # 书外目标降级为纯文本
    return main.decode(), headings


CSS = """
:root { --ink:#1a1a1a; --accent:#1f6f6b; }
html { font-size: 11pt; }
body { font-family: "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
       color: var(--ink); margin: 0; line-height: 1.75; }
.cover { text-align: center; padding: 22vh 0 8vh; page-break-after: always; }
.cover h1 { font-size: 2.2em; letter-spacing: 0.04em; margin: 0.2em 0; }
.cover .sub { color: #555; font-size: 1.1em; }
.cover .meta { color: #777; margin-top: 4em; font-size: 0.9em; }
.toc { page-break-after: always; }
.toc h1 { border-bottom: 2px solid var(--accent); padding-bottom: 0.3em; }
.toc ol { list-style: none; padding-left: 0; }
.toc > ol > li { margin: 0.5em 0; font-weight: 600; }
.toc ol ol { padding-left: 1.5em; font-weight: normal; }
.toc ol ol li { margin: 0.15em 0; }
.chapter { page-break-before: always; }
.chapter h1 { border-bottom: 3px solid var(--accent); padding-bottom: 0.3em; }
.chapter h2 { color: var(--accent); margin-top: 1.6em; }
pre { background: #f6f8fa; border-radius: 4px; padding: 0.8em; overflow-x: auto;
      font-size: 0.85em; }
code { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.9em; }
table { border-collapse: collapse; margin: 1em 0; font-size: 0.9em; }
th, td { border: 1px solid #ccc; padding: 0.3em 0.6em; }
th { background: #eef4f3; }
img { max-width: 100%; }
figure { margin: 1.2em 0; text-align: center; }
figcaption { font-size: 0.85em; color: #555; margin-top: 0.4em; }
@media print {
  .cover { padding-top: 12vh; }
  body { font-size: 10.5pt; }
}
"""


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    parts, toc = [], []
    for label, rel in CHAPTER_FILES:
        f = BOOK / rel
        if not f.exists():
            print(f"merge_book: missing {rel}", file=sys.stderr)
            return 1
        html, h2s = extract_main(f)
        chapter_id = rel.replace("/", "-").replace(".html", "")
        toc.append((label, chapter_id, h2s))
        parts.append(
            f'<section class="chapter" id="{chapter_id}"><h1>{label}</h1>{html}</section>'
        )

    toc_html = ['<section class="toc"><h1>目录</h1><ol>']
    for label, cid, h2s in toc:
        toc_html.append(f'<li><a href="#{cid}">{label}</a><ol>')
        toc_html.extend(f'<li><a href="#{cid}">{h}</a></li>' for h in h2s)
        toc_html.append("</ol></li>")
    toc_html.append("</ol></section>")

    cover = (
        f'<section class="cover"><h1>{BOOK_TITLE}</h1>'
        f'<div class="sub">{BOOK_SUBTITLE}</div>'
        f'<div class="meta">王诗翔 · 中南大学生物医学信息系<br>'
        f'280520Z10 · 64 学时 · 2027 春<br>'
        f'随课程网站同步构建 · CC BY-NC-SA 4.0</div></section>'
    )
    doc = (
        '<!DOCTYPE html><html lang="zh-Hans"><head><meta charset="utf-8">'
        f'<title>{BOOK_TITLE}</title><style>{CSS}</style></head><body>'
        + cover + "\n".join(toc_html) + "\n".join(parts) + "</body></html>"
    )
    out_file = OUT / "r4ds-2027-book.html"
    out_file.write_text(doc, encoding="utf-8")
    n_assets = sum(1 for _ in ASSETS.rglob("*")) if ASSETS.exists() else 0
    print(f"merge_book: {out_file.name} ({len(out_file.read_text()) // 1024} KB, {n_assets} assets)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
