"""Build the static Latin/Greek/math font subsets used by the book and website.

Sources (SIL OFL 1.1, google/fonts variable fonts, fetched 2027-01-01):
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/sourcesans3/SourceSans3%5Bwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/sourcesans3/SourceSans3-Italic%5Bwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/sourceserif4/SourceSerif4%5Bopsz%2Cwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/sourceserif4/SourceSerif4-Italic%5Bopsz%2Cwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/jetbrainsmono/JetBrainsMono-Italic%5Bwght%5D.ttf

Outputs:
  assets/fonts/ttf/*.ttf    — static instances, subset to Latin/Greek/math,
                              installed into the render environment so Typst can
                              find them.
  assets/fonts/woff2/*-math-*.woff2 — variable-weight web subsets carrying the
                              mathematical symbols missing from the Google Fonts
                              latin subsets (≥ ≤ → ← ≈ √ ∑ ≠, sub/superscripts).
                              Referenced by styles/fonts.css. The other 18 base
                              WOFF2 subsets come from the Google Fonts CSS API
                              (see assets/fonts/README.md).

Usage:  python scripts/build_fonts.py --src /path/to/variable-ttf-dir
(requires fonttools + brotli; the source directory is not committed).
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "fonts" / "ttf"
WEB_OUT = ROOT / "assets" / "fonts" / "woff2"

# Latin basic + Latin-1 + Latin Extended-A, Greek, general punctuation,
# sub/superscripts, currency, arrows, mathematical operators, ± × ∞, primes.
UNICODES = (
    "U+0000-00FF,U+0100-017F,U+0370-03FF,U+2000-206F,U+2070-209F,"
    "U+20AC,U+2122,U+2190-2199,U+2212,U+2215,U+221E,U+2248,U+2264-2265,"
    "U+00B1,U+00D7,U+2032-2033,U+2200-22FF"
)

# Symbols the Google Fonts latin subsets omit: ≥ ≤ → ← ≈ √ ∑ ≠, primes,
# super/subscripts (⁻ ₀ ₁ …; U+2099 ₙ is absent from the Source families and
# falls back to the system font), ± ×, set and relation operators. Must match the
# unicode-range blocks in styles/fonts.css.
MATH_UNICODES = (
    "U+00B1,U+00B2-00B3,U+00B9,U+00D7,U+2032-2033,U+2070-207F,U+2080-209F,"
    "U+2190-2199,U+2200-22FF,U+2248,U+2260,U+2264-2265"
)

# (source variable font, axis pins, output file)
INSTANCES = [
    ("SourceSans3-wght.ttf", {"wght": 400}, "SourceSans3-Regular.ttf"),
    ("SourceSans3-wght.ttf", {"wght": 700}, "SourceSans3-Bold.ttf"),
    ("SourceSans3-Italic-wght.ttf", {"wght": 400}, "SourceSans3-It.ttf"),
    ("SourceSans3-Italic-wght.ttf", {"wght": 700}, "SourceSans3-BoldIt.ttf"),
    ("SourceSerif4-opsz-wght.ttf", {"wght": 400, "opsz": 20}, "SourceSerif4-Regular.ttf"),
    ("SourceSerif4-opsz-wght.ttf", {"wght": 700, "opsz": 20}, "SourceSerif4-Bold.ttf"),
    ("SourceSerif4-Italic-opsz-wght.ttf", {"wght": 400, "opsz": 20}, "SourceSerif4-It.ttf"),
    ("SourceSerif4-Italic-opsz-wght.ttf", {"wght": 700, "opsz": 20}, "SourceSerif4-BoldIt.ttf"),
    ("JetBrainsMono-wght.ttf", {"wght": 400}, "JetBrainsMono-Regular.ttf"),
    ("JetBrainsMono-wght.ttf", {"wght": 700}, "JetBrainsMono-Bold.ttf"),
    ("JetBrainsMono-Italic-wght.ttf", {"wght": 400}, "JetBrainsMono-It.ttf"),
]

# (source variable font, output file) — keep the wght (and opsz) axes so a
# single file covers font-weight 400–700 on the web.
WEB_SUBSETS = [
    ("SourceSans3-wght.ttf", "ss3-math-normal.woff2"),
    ("SourceSans3-Italic-wght.ttf", "ss3-math-italic.woff2"),
    ("SourceSerif4-opsz-wght.ttf", "serif4-math-normal.woff2"),
    ("SourceSerif4-Italic-opsz-wght.ttf", "serif4-math-italic.woff2"),
    ("JetBrainsMono-wght.ttf", "jbmono-math-normal.woff2"),
    ("JetBrainsMono-Italic-wght.ttf", "jbmono-math-italic.woff2"),
]


def subset_font(font: TTFont, unicodes: str) -> None:
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.name_languages = ["*"]
    opts.notdef_outline = True
    opts.recalc_bounds = True
    opts.drop_tables += ["FFTM"]
    sub = subset.Subsetter(options=opts)
    sub.populate(unicodes=subset.parse_unicodes(unicodes))
    sub.subset(font)


def build_one(src: Path, axes: dict[str, float], dst: Path, unicodes: str) -> None:
    font = TTFont(str(src))
    instantiateVariableFont(font, axes, inplace=True, updateFontNames=True)
    subset_font(font, unicodes)
    font.save(str(dst))


def build_web_subset(src: Path, dst: Path) -> None:
    font = TTFont(str(src))
    subset_font(font, MATH_UNICODES)
    font.flavor = "woff2"
    font.save(str(dst))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", required=True, help="directory with the variable TTFs")
    args = parser.parse_args()
    src_dir = Path(args.src)
    if not src_dir.is_dir():
        parser.error(f"source directory not found: {src_dir}")

    # Validate every source before writing anything, so a missing file never
    # leaves a half-rebuilt font set behind.
    sources = sorted(
        {name for name, _, _ in INSTANCES} | {name for name, _ in WEB_SUBSETS}
    )
    missing = [name for name in sources if not (src_dir / name).exists()]
    if missing:
        parser.error(f"missing source font(s) in {src_dir}: {', '.join(missing)}")

    OUT.mkdir(parents=True, exist_ok=True)
    WEB_OUT.mkdir(parents=True, exist_ok=True)

    for src_name, axes, out_name in INSTANCES:
        dst = OUT / out_name
        build_one(src_dir / src_name, axes, dst, UNICODES)
        print(f"build_fonts: {out_name} ({dst.stat().st_size // 1024} KB)")

    for src_name, out_name in WEB_SUBSETS:
        dst = WEB_OUT / out_name
        try:
            build_web_subset(src_dir / src_name, dst)
        except ImportError as exc:  # fontTools raises ImportError without brotli
            parser.error(f"writing WOFF2 needs brotli (pip install brotli): {exc}")
        print(f"build_fonts: {out_name} ({dst.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
