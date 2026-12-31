"""Build the static Latin/Greek font subsets used by the book and website.

Sources (SIL OFL 1.1, google/fonts variable fonts, fetched 2027-01-01):
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/sourcesans3/SourceSans3%5Bwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/sourcesans3/SourceSans3-Italic%5Bwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/sourceserif4/SourceSerif4%5Bopsz%2Cwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/sourceserif4/SourceSerif4-Italic%5Bopsz%2Cwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf
  https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/jetbrainsmono/JetBrainsMono-Italic%5Bwght%5D.ttf

Outputs:
  assets/fonts/ttf/*.ttf  — static instances, subset to Latin/Greek/math, installed
                            into the render environment so Typst can find them.
  assets/fonts/woff2/*.woff2, styles/fonts.css — web subsets (downloaded separately
                            from the Google Fonts CSS API; see assets/fonts/README.md).

Usage:  python scripts/build_fonts.py --src /path/to/variable-ttf-dir
(requires fonttools; the source directory is not committed).
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "fonts" / "ttf"

# Latin basic + Latin-1 + Latin Extended-A, Greek, general punctuation,
# sub/superscripts, currency, arrows, mathematical operators, ± × ∞, primes.
UNICODES = (
    "U+0000-00FF,U+0100-017F,U+0370-03FF,U+2000-206F,U+2070-209F,"
    "U+20AC,U+2122,U+2190-2199,U+2212,U+2215,U+221E,U+2248,U+2264-2265,"
    "U+00B1,U+00D7,U+2032-2033,U+2200-22FF"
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
    ("JetBrainsMono-wght.ttf", {"wght": 400}, "JetBrainsMono-Regular.ttf"),
    ("JetBrainsMono-wght.ttf", {"wght": 700}, "JetBrainsMono-Bold.ttf"),
    ("JetBrainsMono-Italic-wght.ttf", {"wght": 400}, "JetBrainsMono-It.ttf"),
]


def build_one(src: Path, axes: dict[str, float], dst: Path, unicodes: str) -> None:
    font = TTFont(str(src))
    instantiateVariableFont(font, axes, inplace=True, updateFontNames=True)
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
    font.save(str(dst))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", required=True, help="directory with the variable TTFs")
    args = parser.parse_args()
    src_dir = Path(args.src)
    if not src_dir.is_dir():
        parser.error(f"source directory not found: {src_dir}")
    OUT.mkdir(parents=True, exist_ok=True)
    for src_name, axes, out_name in INSTANCES:
        src = src_dir / src_name
        if not src.exists():
            parser.error(f"missing source font: {src}")
        dst = OUT / out_name
        build_one(src, axes, dst, UNICODES)
        print(f"build_fonts: {out_name} ({dst.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
