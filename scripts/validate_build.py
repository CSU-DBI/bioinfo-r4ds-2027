"""Validate rendered _site output (AGENTS.md 4.2).

For every non-draft session:
- lectures/lecture-XX-<slug>.html exists, slides/lecture-XX-<slug>.pptx exists;
- pptx is a valid zip that python-pptx can open, has 15-28 slides, and every
  content slide (any layout except 'Title Slide' / 'Section Header') carries
  speaker notes (coverage 100%);
- the rendered HTML has no residual `.qmd` hrefs and links a pptx download;
- sitemap.xml and search.json exist.

Draft sessions are skipped, so the P0 skeleton (all drafts) passes trivially.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"

errors: list[str] = []
checked = {"html": 0, "pptx": 0}


def fail(msg: str) -> None:
    errors.append(msg)


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def is_draft(qmd: Path) -> bool:
    text = qmd.read_text(encoding="utf-8")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            import yaml as _yaml

            meta = _yaml.safe_load(text[4:end]) or {}
            return bool(meta.get("draft"))
    return False


def check_pptx(path: Path) -> None:
    try:
        from pptx import Presentation
    except ImportError:
        fail("python-pptx not installed (pip install -r scripts/requirements.txt)")
        return
    if not zipfile.is_zipfile(path):
        fail(f"{path.name}: not a valid zip")
        return
    try:
        deck = Presentation(path)
    except Exception as exc:  # noqa: BLE001 - report any parser failure as a build error
        fail(f"{path.name}: python-pptx cannot open ({exc})")
        return
    n = len(deck.slides)
    if not 15 <= n <= 28:
        fail(f"{path.name}: {n} slides outside 15-28")
    for i, slide in enumerate(deck.slides, 1):
        layout = slide.slide_layout.name or ""
        if layout in {"Title Slide", "Section Header"}:
            continue
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        if not notes.strip():
            fail(f"{path.name}: slide {i} ({layout}) missing speaker notes")
    checked["pptx"] += 1


def check_lecture_html(path: Path, pptx_name: str) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    # only relative .qmd hrefs are broken internal links; repo-action links
    # point at github.com and are intentional
    if re.search(r'href="(?!https?://|mailto:|#|\.quarto)[^"]*\.qmd["#]', text):
        fail(f"{path.name}: residual .qmd href")
    if pptx_name not in text:
        fail(f"{path.name}: no download link to {pptx_name}")
    checked["html"] += 1


def check_no_empty_pages() -> None:
    """Every rendered page must carry real content; an empty shell (<500 B)
    means a failed render or a draft-suppressed include (e.g. draft: true in a
    {{< include >}} target silently blanked the whole page)."""
    for path in SITE.rglob("*.html"):
        if "_site/libs" in str(path) or path.stat().st_size >= 500:
            continue
        fail(f"{path.relative_to(SITE)}: empty page shell ({path.stat().st_size} B)")


def main() -> int:
    schedule = load(ROOT / "_data" / "schedule.yml")
    if not (SITE / "sitemap.xml").exists():
        fail("_site/sitemap.xml missing")
    if not (SITE / "search.json").exists():
        fail("_site/search.json missing")
    for sess in schedule["sessions"]:
        n, slug, module = sess["session"], sess["slug"], sess["module"]
        lecture_qmd = ROOT / "lectures" / f"lecture-{n:02d}-{slug}.qmd"
        if is_draft(lecture_qmd):
            continue
        html = SITE / "lectures" / f"lecture-{n:02d}-{slug}.html"
        pptx = SITE / "slides" / f"lecture-{n:02d}-{slug}.pptx"
        if not html.exists():
            fail(f"missing rendered lecture: {html.relative_to(SITE)}")
        else:
            check_lecture_html(html, pptx.name)
        if not pptx.exists():
            fail(f"missing rendered deck: {pptx.relative_to(SITE)}")
        else:
            check_pptx(pptx)
    check_no_empty_pages()
    if errors:
        print(f"validate_build: {len(errors)} error(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(
        "validate_build: OK "
        f"({checked['html']} lecture HTML, {checked['pptx']} decks checked; "
        f"{32 - checked['html']} draft sessions skipped)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
