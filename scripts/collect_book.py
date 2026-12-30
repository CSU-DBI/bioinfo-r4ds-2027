#!/usr/bin/env python3
"""Archive the Quarto book build into the course website.

Input (produced by `cd book && quarto render`):
  book/_book/index.html + chapter pages   → HTML book (served at _site/book/)
  book/_book/*.pdf                        → _site/downloads/r4ds-2027-book.pdf
  book/_book/*.epub                       → _site/downloads/r4ds-2027-book.epub

All three formats come from Quarto's native book pipeline (HTML theme, Typst PDF,
EPUB with cover) — no custom HTML merging or headless-Chrome printing.

Usage: python3 scripts/collect_book.py [--check]
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_OUT = ROOT / "book" / "_book"
SITE = ROOT / "_site"
SITE_BOOK = SITE / "book"
DOWNLOADS = SITE / "downloads"
PDF = DOWNLOADS / "r4ds-2027-book.pdf"
EPUB = DOWNLOADS / "r4ds-2027-book.epub"
STALE_SINGLE_HTML = DOWNLOADS / "r4ds-2027-book.html"


def find_one(suffix: str) -> Path | None:
    hits = sorted(BOOK_OUT.glob(f"*{suffix}"))
    return hits[0] if hits else None


def fail(msg: str) -> int:
    print(f"collect_book: {msg}", file=sys.stderr)
    return 1


def main() -> int:
    if "--check" in sys.argv:
        missing = [
            str(p.relative_to(ROOT))
            for p in (SITE_BOOK / "index.html", PDF, EPUB)
            if not p.exists()
        ]
        if missing:
            return fail(f"missing book artifacts: {missing}")
        print("collect_book: OK (book site + PDF + EPUB deployed)")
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
    shutil.copy2(epub, EPUB)
    if STALE_SINGLE_HTML.exists():
        STALE_SINGLE_HTML.unlink()

    n_pages = len(list((SITE_BOOK / "chapters").glob("*.html"))) if (SITE_BOOK / "chapters").exists() else 0
    print(
        f"collect_book: book site ✓ ({n_pages + 3} pages), "
        f"pdf ✓ ({PDF.stat().st_size // 1024} KB), "
        f"epub ✓ ({EPUB.stat().st_size // 1024} KB)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
