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
from urllib.parse import unquote

import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"

errors: list[str] = []
checked = {"html": 0, "pptx": 0, "abs_html": 0}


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
        check_slide_layout(path, slide, i)
    checked["pptx"] += 1


def check_slide_layout(path: Path, slide, index: int) -> None:
    """AGENTS.md 2.6 density rules, verified on the rendered deck:
    <= 5 body paragraphs per text shape and no leftover Courier code font."""
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    def walk(shapes):
        for shape in shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                yield from walk(shape.shapes)
            elif getattr(shape, "has_table", False) and shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        yield cell.text_frame
            elif getattr(shape, "has_text_frame", False) and shape.has_text_frame:
                yield shape.text_frame

    title_id = slide.shapes.title.shape_id if slide.shapes.title is not None else None
    for shape in slide.shapes:
        if shape.shape_id == title_id or shape.name == "r4ds-footer":
            continue
        frames = []
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            frames = list(walk(shape.shapes))
        elif getattr(shape, "has_table", False) and shape.has_table:
            frames = list(walk([shape]))
        elif getattr(shape, "has_text_frame", False) and shape.has_text_frame:
            frames = [shape.text_frame]
        for tf in frames:
            paras = [p for p in tf.paragraphs if p.text.strip()]
            if len(paras) > 5:
                fail(f"{path.name}: slide {index} shape {shape.name!r} has {len(paras)} paragraphs (max 5)")
            for para in paras:
                for run in para.runs:
                    if run.font.name in {"Courier", "Courier New"}:
                        fail(f"{path.name}: slide {index} still uses {run.font.name} (expected Consolas)")


def check_lecture_html(path: Path, pptx_name: str) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    # only relative .qmd hrefs are broken internal links; repo-action links
    # point at github.com and are intentional
    if re.search(r'href="(?!https?://|mailto:|#|\.quarto)[^"]*\.qmd["#]', text):
        fail(f"{path.name}: residual .qmd href")
    if pptx_name not in text:
        fail(f"{path.name}: no download link to {pptx_name}")
    checked["html"] += 1


def main_html(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'<main[^>]*id="quarto-document-content"[^>]*>(.*?)</main>', text, re.DOTALL)
    return m.group(1) if m else ""


def check_modules(schedule: dict) -> None:
    """Each module page's main content must link to every session of that module."""
    by_mod: dict[int, list[dict]] = {}
    for sess in schedule["sessions"]:
        by_mod.setdefault(sess["module"], []).append(sess)
    for mod, sessions in sorted(by_mod.items()):
        pages = sorted((SITE / "modules").glob(f"module-{mod:02d}-*.html"))
        if len(pages) != 1:
            fail(f"modules/module-{mod:02d}-*.html: expected 1 rendered page, found {len(pages)}")
            continue
        content = main_html(pages[0])
        for sess in sessions:
            n, slug = sess["session"], sess["slug"]
            href = f"../lectures/lecture-{n:02d}-{slug}.html"
            if f'href="{href}"' not in content and f'href="lectures/lecture-{n:02d}-{slug}.html"' not in content:
                fail(f"{pages[0].name}: main content lacks link to S{n:02d} ({slug})")


def site_base_url() -> str:
    quarto = yaml.safe_load((ROOT / "_quarto.yml").read_text(encoding="utf-8"))
    base = ((quarto.get("website") or {}).get("site-url") or "").rstrip("/")
    return base + "/"


def resolve_site_target(rel: str) -> bool:
    rel = unquote(rel)
    if not rel:
        return (SITE / "index.html").exists()
    rel = rel.lstrip("/")
    cand = SITE / rel
    if rel.endswith("/"):
        return (cand / "index.html").exists()
    return cand.exists() or (cand / "index.html").exists()


def absolute_url_failures(text: str, base: str, label: str) -> list[str]:
    out = []
    pat = re.compile(re.escape(base) + r"""([^"'\s<>()#?]*)""")
    for m in pat.finditer(text):
        rel = m.group(1)
        if not resolve_site_target(rel):
            out.append(f"{label}: absolute site URL target missing: {base}{rel}")
    return out


def check_absolute_urls() -> None:
    """Scan rendered HTML, book EPUB and PDF URI annotations for internal
    absolute URLs (site-url/...) whose target file is absent from _site.
    Offline lychee excludes absolute URLs, so this closes that blind spot."""
    base = site_base_url()
    checked["abs_html"] = 0
    for path in SITE.rglob("*.html"):
        if any(part in {"site_libs", "libs", "node_modules"} for part in path.parts):
            continue
        failures = absolute_url_failures(
            path.read_text(encoding="utf-8", errors="replace"), base, str(path.relative_to(SITE)))
        for msg in failures:
            fail(msg)
        checked["abs_html"] += 1

    epub = SITE / "downloads" / "r4ds-2027-book.epub"
    if epub.exists():
        with zipfile.ZipFile(epub) as zf:
            for name in zf.namelist():
                if not name.lower().endswith((".xhtml", ".html", ".opf")):
                    continue
                text = zf.read(name).decode("utf-8", errors="replace")
                for msg in absolute_url_failures(text, base, f"EPUB:{name}"):
                    fail(msg)
    else:
        fail("missing EPUB: downloads/r4ds-2027-book.epub")

    pdf = SITE / "downloads" / "r4ds-2027-book.pdf"
    if pdf.exists():
        try:
            from pypdf import PdfReader
        except ImportError:
            fail("pypdf not installed (pip install -r scripts/requirements.txt)")
        else:
            reader = PdfReader(pdf)
            for i, page in enumerate(reader.pages, 1):
                for annot in page.get("/Annots", []) or []:
                    obj = annot.get_object()
                    action = obj.get("/A")
                    uri = action.get("/URI") if action else None
                    if uri and str(uri).startswith(base):
                        rel = str(uri)[len(base):]
                        if not resolve_site_target(rel):
                            fail(f"PDF p{i}: absolute site URL target missing: {uri}")
    else:
        fail("missing PDF: downloads/r4ds-2027-book.pdf")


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
    check_modules(schedule)
    check_absolute_urls()
    check_no_empty_pages()
    if errors:
        print(f"validate_build: {len(errors)} error(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(
        "validate_build: OK "
        f"({checked['html']} lecture HTML, {checked['pptx']} decks, "
        f"{checked['abs_html']} HTML/EPUB/PDF absolute-URL checks; "
        f"{32 - checked['html']} draft sessions skipped)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
