#!/usr/bin/env python3
"""Archive the Quarto book build into the course website.

Input (produced by `cd book && quarto render`):
  book/_book/index.html + chapter pages   → HTML book (served at _site/book/)
  book/_book/*.pdf                        → _site/downloads/r4ds-2027-book.pdf
  book/_book/*.epub                       → _site/downloads/r4ds-2027-book.epub
  _site/sitemap.xml                       ← 追加 book/ 全部 HTML 页的 canonical URL

All three formats come from Quarto's native book pipeline (HTML theme, Typst PDF,
EPUB with cover) — no custom HTML merging or headless-Chrome printing. The EPUB
is copied with the self-hosted Latin/Greek/math TTF subsets (assets/fonts/ttf)
embedded and declared via @font-face, so e-readers that honour embedded fonts
render the same typography as the website and PDF.

Usage: python3 scripts/collect_book.py [--check]
"""
from __future__ import annotations

import os
import posixpath
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BOOK_OUT = ROOT / "book" / "_book"
SITE = ROOT / "_site"
SITE_BOOK = SITE / "book"
DOWNLOADS = SITE / "downloads"
PDF = DOWNLOADS / "r4ds-2027-book.pdf"
EPUB = DOWNLOADS / "r4ds-2027-book.epub"
STALE_SINGLE_HTML = DOWNLOADS / "r4ds-2027-book.html"
FONT_DIR = ROOT / "assets" / "fonts" / "ttf"
SITEMAP = SITE / "sitemap.xml"
QUARTO_CFG = ROOT / "_quarto.yml"

# (file, family, style, weight) — must match scripts/build_fonts.py INSTANCES.
FONT_FACES = [
    ("SourceSans3-Regular.ttf", "Source Sans 3", "normal", "400"),
    ("SourceSans3-It.ttf", "Source Sans 3", "italic", "400"),
    ("SourceSans3-Bold.ttf", "Source Sans 3", "normal", "700"),
    ("SourceSans3-BoldIt.ttf", "Source Sans 3", "italic", "700"),
    ("SourceSerif4-Regular.ttf", "Source Serif 4", "normal", "400"),
    ("SourceSerif4-It.ttf", "Source Serif 4", "italic", "400"),
    ("SourceSerif4-Bold.ttf", "Source Serif 4", "normal", "700"),
    ("SourceSerif4-BoldIt.ttf", "Source Serif 4", "italic", "700"),
    ("JetBrainsMono-Regular.ttf", "JetBrains Mono", "normal", "400"),
    ("JetBrainsMono-It.ttf", "JetBrains Mono", "italic", "400"),
    ("JetBrainsMono-Bold.ttf", "JetBrains Mono", "normal", "700"),
]


def find_one(suffix: str) -> Path | None:
    hits = sorted(BOOK_OUT.glob(f"*{suffix}"))
    return hits[0] if hits else None


def fail(msg: str) -> int:
    print(f"collect_book: {msg}", file=sys.stderr)
    return 1


def font_face_css(fonts_rel: str) -> str:
    rules = ["\n/* 内嵌字体：拉丁/希腊/数学子集（SIL OFL 1.1，assets/fonts/ttf） */"]
    for file_name, family, style, weight in FONT_FACES:
        rules.append(
            "@font-face {\n"
            f'  font-family: "{family}";\n'
            f"  font-style: {style};\n"
            f"  font-weight: {weight};\n"
            f'  src: url("{fonts_rel}/{file_name}") format("truetype");\n'
            "}"
        )
    return "\n".join(rules) + "\n"


def copy_epub_with_fonts(src: Path, dst: Path) -> None:
    """Write dst as a copy of src with the TTF subsets added to the manifest."""
    missing = [name for name, *_ in FONT_FACES if not (FONT_DIR / name).exists()]
    if missing:
        raise FileNotFoundError(f"missing font subsets in {FONT_DIR}: {', '.join(missing)}")

    with zipfile.ZipFile(src) as zin:
        names = zin.namelist()
        opf_names = [n for n in names if n.endswith(".opf")]
        if len(opf_names) != 1:
            raise ValueError(f"expected exactly one OPF in {src.name}, found {opf_names}")
        opf_name = opf_names[0]
        opf = zin.read(opf_name).decode("utf-8")
        if 'href="fonts/' in opf:
            shutil.copy2(src, dst)
            return

        css_names = [n for n in names if n.startswith("EPUB/styles/") and n.endswith(".css")]
        if not css_names:
            raise ValueError(f"no stylesheet under EPUB/styles/ in {src.name}")
        css_name = css_names[0]

        fonts_dir = posixpath.join(posixpath.dirname(opf_name), "fonts")
        fonts_rel = posixpath.relpath(fonts_dir, posixpath.dirname(opf_name))
        css_fonts_rel = posixpath.relpath(fonts_dir, posixpath.dirname(css_name))

        items = "".join(
            f'    <item id="font-{Path(name).stem.lower()}" href="{fonts_rel}/{name}" '
            'media-type="application/vnd.ms-opentype" />\n'
            for name, *_ in FONT_FACES
        )
        match = re.search(r"([ \t]*)</manifest>", opf)
        if not match:
            raise ValueError(f"no </manifest> in {opf_name}")
        opf = opf[: match.start()] + items + opf[match.start() :]

        css = zin.read(css_name).decode("utf-8")
        if "@font-face" not in css:
            css += font_face_css(css_fonts_rel)

        tmp_fd, tmp_name = tempfile.mkstemp(dir=dst.parent, suffix=".epub.tmp")
        os.close(tmp_fd)
        tmp = Path(tmp_name)
        try:
            with zipfile.ZipFile(tmp, "w") as zout:
                for name in names:
                    data = zin.read(name)
                    if name == opf_name:
                        data = opf.encode("utf-8")
                    elif name == css_name:
                        data = css.encode("utf-8")
                    if name == "mimetype":
                        # EPUB requires mimetype first and stored uncompressed
                        zout.writestr(zipfile.ZipInfo("mimetype"), data, compress_type=zipfile.ZIP_STORED)
                    else:
                        zout.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)
                for file_name, *_ in FONT_FACES:
                    zout.write(
                        FONT_DIR / file_name,
                        f"{fonts_dir}/{file_name}",
                        compress_type=zipfile.ZIP_DEFLATED,
                    )
            os.replace(tmp, dst)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise


def site_base() -> str:
    cfg = yaml.safe_load(QUARTO_CFG.read_text(encoding="utf-8"))
    return str(cfg["website"]["site-url"]).rstrip("/")


def book_page_urls(base: str) -> list[str]:
    """Canonical URLs for every HTML page archived under _site/book/."""
    if not SITE_BOOK.exists():
        return []
    rels = sorted(p.relative_to(SITE_BOOK).as_posix() for p in SITE_BOOK.rglob("*.html"))
    return [f"{base}/book/{rel}" for rel in rels]


def slide_urls(base: str) -> list[str]:
    """Canonical URLs for every rendered PPTX under _site/slides/."""
    slides_dir = SITE / "slides"
    if not slides_dir.exists():
        return []
    return [f"{base}/slides/{p.name}" for p in sorted(slides_dir.glob("*.pptx"))]


def sitemap_urls(base: str) -> list[str]:
    return book_page_urls(base) + slide_urls(base)


def update_sitemap() -> int:
    """Append book HTML and slides PPTX URLs to Quarto's sitemap.

    Quarto generates _site/sitemap.xml from the website project only, so book
    pages (separate subproject) and rendered PPTX downloads are added here.
    Existing base-site entries are preserved verbatim; previously appended
    /book/ and /slides/ entries are replaced, which keeps repeated
    `make collect` runs idempotent.
    """
    if not SITEMAP.exists():
        return 0
    base = site_base()
    text = SITEMAP.read_text(encoding="utf-8")
    prefixes = (base + "/book/", base + "/slides/")
    entry_re = re.compile(
        r"(?m)^[ \t]*<url>\s*<loc>([^<]*)</loc>.*?</url>[ \t]*\n?", re.DOTALL
    )
    text = entry_re.sub(
        lambda m: "" if m.group(1).startswith(prefixes) else m.group(0), text
    )
    urls = sitemap_urls(base)
    entries = "".join(f"  <url>\n    <loc>{u}</loc>\n  </url>\n" for u in urls)
    if "</urlset>" not in text:
        raise ValueError("sitemap.xml has no </urlset>")
    text = text.replace("</urlset>", entries + "</urlset>")
    SITEMAP.write_text(text, encoding="utf-8")
    return len(urls)


def check_sitemap() -> str | None:
    """Validate sitemap XML, unique <loc>s, and book/PPTX coverage."""
    import xml.etree.ElementTree as ET

    if not SITEMAP.exists():
        return "missing _site/sitemap.xml"
    try:
        root = ET.parse(SITEMAP).getroot()
    except ET.ParseError as exc:
        return f"invalid sitemap.xml: {exc}"
    locs = [el.text.strip() for el in root.iter() if el.tag.endswith("loc") and el.text]
    if len(locs) != len(set(locs)):
        return "sitemap.xml contains duplicate <loc> entries"
    base = site_base()
    expected = set(sitemap_urls(base))
    missing = sorted(expected - set(locs))
    if missing:
        return f"sitemap.xml missing {len(missing)} book/slide URL(s): {missing[:3]}"
    prefixes = (base + "/book/", base + "/slides/")
    stale = sorted(u for u in locs if u.startswith(prefixes) and u not in expected)
    if stale:
        return f"sitemap.xml lists stale book/slide URL(s): {stale[:3]}"
    return None


def main() -> int:
    if "--check" in sys.argv:
        missing = [
            str(p.relative_to(ROOT))
            for p in (SITE_BOOK / "index.html", PDF, EPUB)
            if not p.exists()
        ]
        if missing:
            return fail(f"missing book artifacts: {missing}")
        with zipfile.ZipFile(EPUB) as zf:
            embedded = {
                n: zf.read(n)
                for n in zf.namelist()
                if n.startswith("EPUB/fonts/") and n.endswith(".ttf")
            }
        if len(embedded) != len(FONT_FACES):
            return fail(f"EPUB embeds {len(embedded)} fonts, expected {len(FONT_FACES)}")
        for file_name, *_ in FONT_FACES:
            data = embedded.get(f"EPUB/fonts/{file_name}")
            if data is None:
                return fail(f"EPUB is missing embedded font {file_name}")
            if data != (FONT_DIR / file_name).read_bytes():
                return fail(f"EPUB font {file_name} differs from assets/fonts/ttf")
        sitemap_error = check_sitemap()
        if sitemap_error:
            return fail(sitemap_error)
        base = site_base()
        n_book = len(book_page_urls(base))
        n_slides = len(slide_urls(base))
        print(
            f"collect_book: OK (book site + PDF + EPUB with embedded fonts; "
            f"sitemap covers {n_book} book pages + {n_slides} slides)"
        )
        return 0

    if not (BOOK_OUT / "index.html").exists():
        return fail("book/_book not rendered — run `make book` first")
    pdf, epub = find_one(".pdf"), find_one(".epub")
    if pdf is None or epub is None:
        return fail(f"missing PDF/EPUB in book/_book (pdf={pdf}, epub={epub})")

    # HTML book → _site/book/（整目录替换，确保章页与资源文件一致）
    if SITE_BOOK.exists():
        shutil.rmtree(SITE_BOOK)
    shutil.copytree(
        BOOK_OUT,
        SITE_BOOK,
        ignore=shutil.ignore_patterns("*.pdf", "*.epub"),  # PDF/EPUB 单独归档到 downloads/
    )

    # PDF / EPUB → _site/downloads/
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pdf, PDF)
    try:
        copy_epub_with_fonts(epub, EPUB)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        return fail(f"EPUB font embedding failed: {exc}")
    if STALE_SINGLE_HTML.exists():
        STALE_SINGLE_HTML.unlink()
    try:
        n_sitemap = update_sitemap()
    except (OSError, ValueError, KeyError) as exc:
        return fail(f"sitemap update failed: {exc}")

    n_pages = len(list((SITE_BOOK / "chapters").glob("*.html"))) if (SITE_BOOK / "chapters").exists() else 0
    print(
        f"collect_book: book site ✓ ({n_pages + 3} pages), "
        f"pdf ✓ ({PDF.stat().st_size // 1024} KB), "
        f"epub ✓ ({EPUB.stat().st_size // 1024} KB, {len(FONT_FACES)} embedded fonts), "
        f"sitemap +{n_sitemap} book/slide URL(s)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
