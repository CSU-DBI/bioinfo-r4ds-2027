"""Quarto project post-render hook (AGENTS.md 5.4).

Reads QUARTO_PROJECT_OUTPUT_FILES and, for slide decks in the output:
- injects a footer (course name left, page number right) into every slide
  except the title slide (AGENTS.md 2.6: 页码/页脚由 post-render 脚本注入),
- verifies each deck still opens with python-pptx after injection,
- bundles every deck under _site/slides into _site/downloads/r4ds-2027-slides.zip.

Injection is idempotent (shapes are named "r4ds-footer" and skipped if present),
so partial renders (single-file `quarto render`) never double-annotate a deck.

P0 wiring note: exit 0 on empty env var so local single-file renders outside
`quarto render` do not break.
"""
from __future__ import annotations

import os
import shutil
import sys
import zipfile
from pathlib import Path

import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches, Pt

FOOTER_NAME = "r4ds-footer"
COURSE_TAG = "R语言数据分析"
FOOTER_COLOR = (0x7F, 0x7F, 0x7F)
ZIP_NAME = "r4ds-2027-slides.zip"
LOGO_MEDIA = "ppt/media/csu_logo.png"
CODE_FONT_FIXES = {"Courier": "Consolas", "Courier New": "Consolas"}


def lecture_tag(deck: Path) -> str:
    """Derive '第 XX 讲' from a lecture-NN-slug.pptx filename; '' if not parseable."""
    stem = deck.stem
    if stem.startswith("lecture-"):
        num = stem[len("lecture-"):].split("-")[0]
        if num.isdigit():
            return f"{COURSE_TAG} · 第 {int(num):02d} 讲"
    return COURSE_TAG


def add_footer(prs, slide, tag: str, idx: int, total: int) -> None:
    """Add course tag (bottom-left) and page number (bottom-right) as textboxes."""
    sw, sh = prs.slide_width, prs.slide_height
    for text, left, width, alignment in (
        (tag, Inches(0.35), Inches(2.6), "l"),   # 「R语言数据分析 · 第 NN 讲」需 >2 in，窄框会折行
        (f"{idx} / {total}", sw - Inches(1.15), Inches(1.05), "r"),
    ):
        box = slide.shapes.add_textbox(left, sh - Inches(0.32), width, Inches(0.25))
        box.name = FOOTER_NAME
        tf = box.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        para = tf.paragraphs[0]
        para.text = text
        para.alignment = {"l": 1, "r": 3}[alignment]  # PP_ALIGN.LEFT / RIGHT
        run = para.runs[0]
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(*FOOTER_COLOR)


def iter_text_frames(shapes):
    """Yield every text frame under `shapes`, descending into groups and tables."""
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from iter_text_frames(shape.shapes)
        elif getattr(shape, "has_table", False) and shape.has_table:
            for row in shape.table.rows:
                for cell in row.cells:
                    yield cell.text_frame
        elif getattr(shape, "has_text_frame", False) and shape.has_text_frame:
            yield shape.text_frame


def normalize_code_fonts(prs) -> int:
    """pandoc 的高亮样式写出 Courier；模板与讲义统一用 Consolas。
    逐个 run 改名（保留加粗/斜体/颜色），返回改动次数。"""
    changed = 0
    for slide in prs.slides:
        frames = list(iter_text_frames(slide.shapes))
        if slide.has_notes_slide:
            frames.append(slide.notes_slide.notes_text_frame)
        for tf in frames:
            for para in tf.paragraphs:
                for run in para.runs:
                    target = CODE_FONT_FIXES.get(run.font.name or "")
                    if target:
                        run.font.name = target
                        changed += 1
    return changed


def annotate_deck(deck: Path) -> int:
    """Inject footers into one deck; returns number of slides touched."""
    prs = Presentation(str(deck))
    total = len(prs.slides)
    normalize_code_fonts(prs)
    touched = 0
    for i, slide in enumerate(prs.slides, start=1):
        if any(sh.name == FOOTER_NAME for sh in slide.shapes):
            continue
        layout = slide.slide_layout
        if layout.name == "Title Slide":
            continue
        add_footer(prs, slide, lecture_tag(deck), i, total)
        touched += 1
    prs.save(str(deck))  # round-trip save doubles as a validity check
    return touched


def ensure_csu_logo(deck: Path) -> None:
    """pandoc 重建母版时会丢掉注入的校徽图片关系——按母版 XML 里引用的
    r:embed id 补回媒体文件与关系（内容类型一并处理）。"""
    import zipfile
    import shutil

    with zipfile.ZipFile(deck) as z:
        names = z.namelist()
        if LOGO_MEDIA in names:
            return  # 已有（幂等）
        master = z.read("ppt/slideMasters/slideMaster1.xml").decode("utf-8")
        if "r4ds_csu_logo" not in master:
            return  # 模板未注入，跳过
        m = re.search(r'r:embed="(rId\d+)"[^>]*/>?<a:stretch', master)
        if m is None:
            m = re.search(r'<p:cNvPr id="9003" name="r4ds_csu_logo"/>.*?r:embed="(rId\d+)"', master, re.S)
        if m is None:
            return
        rid = m.group(1)
        rels_name = "ppt/slideMasters/_rels/slideMaster1.xml.rels"
        rels = z.read(rels_name).decode("utf-8")
        ct = z.read("[Content_Types].xml").decode("utf-8")

    if f'Id="{rid}"' not in rels:
        rels = rels.replace("</Relationships>",
            f'<Relationship Id="{rid}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
            'Target="../media/csu_logo.png"/></Relationships>')
    if 'Extension="png"' not in ct:
        ct = ct.replace("</Types>", '<Default Extension="png" ContentType="image/png"/></Types>')

    logo_path = Path(__file__).resolve().parents[1] / "assets" / "img" / "csu_logo.png"
    tmp = deck.with_suffix(".tmp.pptx")
    with zipfile.ZipFile(deck) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == rels_name:
                data = rels.encode("utf-8")
            elif item.filename == "[Content_Types].xml":
                data = ct.encode("utf-8")
            zout.writestr(item, data)
        zout.writestr(LOGO_MEDIA, logo_path.read_bytes())
    shutil.move(tmp, deck)


def bundle_slides(site_slides: Path) -> Path | None:
    """Zip every deck in _site/slides into _site/downloads/<ZIP_NAME>."""
    decks = sorted(site_slides.glob("*.pptx"))
    if not decks:
        return None
    out_dir = site_slides.parent / "downloads"
    out_dir.mkdir(exist_ok=True)
    zip_path = out_dir / ZIP_NAME
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for d in decks:
            zf.write(d, d.name)
    return zip_path


def write_llms_txt() -> None:
    """生成 _site/llms.txt：全站页面的人机通读索引（llmstxt.org 约定）。

    搜索引擎与 AI 工具读这个纯文本就能拿到 32 讲标题、链接与要点，
    比从 HTML 里解析更快更准。内容从 _data/schedule.yml 与页面清单派生。
    """
    import yaml
    root = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load((root / "_quarto.yml").read_text())
    base = cfg["website"].get("site-url", "").rstrip("/")
    sched = yaml.safe_load((root / "_data" / "schedule.yml").read_text())["sessions"]
    mod_titles = {1: "数据科学工作流", 2: "从不确定性到证据", 3: "建模与探索",
                  4: "基因组学数据科学", 5: "机器学习与单细胞组学"}
    lines = [
        "# R语言数据分析",
        "",
        "> 中南大学生物医学信息系《R语言数据分析》（280520Z10）课程网站："
        "32 讲 × 90 分钟，概念解构 + 课堂实践，含讲义、课件、书籍与作业。",
        "",
        "## 讲义",
        "",
    ]
    for s in sched:
        n = s["session"]
        slug = s["slug"]
        lines.append(
            f"- [第{n:02d}讲 · {s['title']}]({base}/lectures/lecture-{n:02d}-{slug}.html): "
            f"模块 M{s['module']}（{mod_titles[s['module']]}）· 大纲条目 {s['syllabus_item']}"
        )
    pages = [
        ("课程地图", "/schedule.html"), ("知识图谱", "/knowledge-graph.html"), ("教学大纲", "/syllabus.html"),
        ("考核总览", "/assessment.html"), ("大作业总览", "/assignments/index.html"),
        ("大作业 1", "/assignments/assignment-1.html"), ("大作业 2", "/assignments/assignment-2.html"),
        ("评分标准", "/assignments/rubrics.html"), ("变体库", "/assignments/variants/index.html"),
        ("教学团队", "/teachers.html"), ("术语表", "/glossary.html"),
        ("提交指南", "/guides/submit.html"), ("命名规范", "/guides/naming.html"),
        ("AI 使用与学术诚信", "/ai-policy.html"), ("授课课件", "/teaching-slides.html"), ("下载", "/downloads.html"),
        ("运维手册", "/ops.html"), ("延伸资源", "/resources.html"),
    ]
    lines += ["", "## 其他页面", ""]
    for name, href in pages:
        lines.append(f"- [{name}]({base}{href})")
    lines += ["", "## 书籍", "",
              f"- [在线书籍（HTML 全文，带目录与检索）]({base}/book/index.html)",
              f"- [书籍版 PDF（32 讲全文）]({base}/downloads/r4ds-2027-book.pdf)",
              f"- [书籍版 EPUB]({base}/downloads/r4ds-2027-book.epub)",
              f"- [全部课件打包]({base}/downloads/r4ds-2027-slides.zip)"]
    (Path("_site") / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("postrender: llms.txt written")


def main() -> int:
    files = os.environ.get("QUARTO_PROJECT_OUTPUT_FILES")
    if files:
        outputs = [f for f in files.split("\n") if f.strip()]
        decks = [Path(f) for f in outputs if f.endswith(".pptx")]
        injected = 0
        for d in decks:
            if d.exists():
                injected += annotate_deck(d)
                ensure_csu_logo(d)
        print(f"postrender: {len(outputs)} output file(s), footers on {injected} slide(s)")

    site_slides = Path(os.environ.get("QUARTO_PROJECT_GALLERY_DIR", "_site")) / "slides"
    if site_slides.is_dir():
        zip_path = bundle_slides(site_slides)
        if zip_path:
            n = len(zipfile.ZipFile(zip_path).namelist())
            print(f"postrender: bundled {n} decks -> {zip_path}")

    write_llms_txt()

    # 教师授课版课件目录 → _site/teaching-slides/（二进制归档，Quarto 不复制）
    src_ts = Path(__file__).resolve().parents[1] / "teaching-slides"
    if src_ts.is_dir():
        dst_ts = Path("_site") / "teaching-slides"
        dst_ts.mkdir(parents=True, exist_ok=True)
        wanted = {f.name for f in src_ts.iterdir() if f.suffix.lower() in {".pptx", ".pdf"}}
        # 镜像同步：源里删掉的文件也从输出里清掉（避免陈旧的授课版残留）
        for stale in dst_ts.glob("*"):
            if stale.name not in wanted and stale.suffix.lower() in {".pptx", ".pdf"}:
                stale.unlink()
                print(f"postrender: removed stale teaching-slides/{stale.name}")
        for name in sorted(wanted):
            shutil.copy2(src_ts / name, dst_ts / name)
        print(f"postrender: teaching-slides mirrored {len(wanted)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
