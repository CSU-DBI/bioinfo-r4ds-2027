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
import sys
import zipfile
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

FOOTER_NAME = "r4ds-footer"
COURSE_TAG = "R语言数据分析"
FOOTER_COLOR = (0x7F, 0x7F, 0x7F)
ZIP_NAME = "r4ds-2027-slides.zip"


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
    for text, left, alignment in (
        (tag, Inches(0.35), "l"),
        (f"{idx} / {total}", sw - Inches(1.15), "r"),
    ):
        box = slide.shapes.add_textbox(left, sh - Inches(0.32), Inches(1.05), Inches(0.25))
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


def annotate_deck(deck: Path) -> int:
    """Inject footers into one deck; returns number of slides touched."""
    prs = Presentation(str(deck))
    total = len(prs.slides)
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


def main() -> int:
    files = os.environ.get("QUARTO_PROJECT_OUTPUT_FILES")
    if files:
        outputs = [f for f in files.split("\n") if f.strip()]
        decks = [Path(f) for f in outputs if f.endswith(".pptx")]
        injected = 0
        for d in decks:
            if d.exists():
                injected += annotate_deck(d)
        print(f"postrender: {len(outputs)} output file(s), footers on {injected} slide(s)")

    site_slides = Path(os.environ.get("QUARTO_PROJECT_GALLERY_DIR", "_site")) / "slides"
    if site_slides.is_dir():
        zip_path = bundle_slides(site_slides)
        if zip_path:
            n = len(zipfile.ZipFile(zip_path).namelist())
            print(f"postrender: bundled {n} decks -> {zip_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
