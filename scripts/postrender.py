"""Quarto project post-render hook (AGENTS.md 5.4).

Reads QUARTO_PROJECT_OUTPUT_FILES and, once slide decks exist (P1+), will:
- inject footer / page numbers into each .pptx,
- verify picture alt text (descr) and speaker-notes coverage,
- bundle all decks into _site/downloads/r4ds-2027-slides.zip.

P0 scope: verify environment wiring only (exit 0 on empty or missing env var so
local single-file renders outside `quarto render` do not break).
"""
from __future__ import annotations

import os
import sys

def main() -> int:
    files = os.environ.get("QUARTO_PROJECT_OUTPUT_FILES")
    if not files:
        return 0
    outputs = [f for f in files.split("\n") if f.strip()]
    decks = [f for f in outputs if f.endswith(".pptx")]
    print(f"postrender: {len(outputs)} output file(s), {len(decks)} pptx (post-processing lands in P1)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
