"""Patch the PPTX theme fonts in assets/slides/reference.pptx (raw XML).

python-pptx has no public API for theme1.xml, so we edit the XML directly:
- set <a:latin>/<a:ea>/<a:cs> typefaces in the theme font scheme so Chinese text
  uses Microsoft YaHei instead of falling back to SimSun (Pandoc's default
  template leaves a:ea empty, which maps Hans -> SimSun);
- keep minor/major latin fonts readable for code.

Run:  python3 scripts/patch_reference_pptx.py [--check]
Idempotent: re-running produces the same file.
"""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "assets" / "slides" / "reference.pptx"

MAJOR_LATIN = "Georgia"
MINOR_LATIN = "Calibri"
EA_FONT = "Microsoft YaHei"


def patch_theme_xml(xml: str) -> str:
    for scheme, latin in (("majorFont", MAJOR_LATIN), ("minorFont", MINOR_LATIN)):
        block = _font_block(xml, scheme)
        if block is None:
            raise ValueError(f"theme1.xml: fontScheme/{scheme} not found")
        new_block = _set_typefaces(block, latin=latin, ea=EA_FONT)
        # per-script override wins over a:ea; force Simplified Chinese to YaHei too
        new_block = re.sub(
            r'(<a:font script="Hans" typeface=")[^"]*(")',
            rf"\g<1>{EA_FONT}\g<2>",
            new_block,
        )
        xml = xml.replace(block, new_block)
    return xml


def _font_block(xml: str, scheme: str) -> str | None:
    start = xml.find(f"<a:{scheme}>")
    if start == -1:
        return None
    end = xml.find(f"</a:{scheme}>", start)
    return xml[start : end + len(f"</a:{scheme}>")] if end != -1 else None


def _set_typefaces(block: str, latin: str, ea: str) -> str:
    block = _replace_or_insert(block, "a:latin", latin)
    block = _replace_or_insert(block, "a:ea", ea)
    return block


def _replace_or_insert(block: str, tag: str, typeface: str) -> str:
    replacement = f'<{tag} typeface="{typeface}"/>'
    start = block.find(f"<{tag}")
    if start != -1:
        end = block.find("/>", start)
        return block[:start] + replacement + block[end + 2 :]
    # insert right after the first <a:font script=...> group start: put after <a:font script="Hans" .../>
    anchor = block.find('<a:font script="Hans"')
    if anchor != -1:
        anchor_end = block.find("/>", anchor) + 2
    else:
        anchor_end = block.find(">") + 1  # fallback: right after <a:latin|a:ea parent open
    return block[:anchor_end] + replacement + block[anchor_end:]


def main() -> int:
    check = "--check" in sys.argv
    if not REF.exists():
        print(f"missing {REF.relative_to(ROOT)}; run quarto pandoc export first")
        return 1
    tmp = REF.with_suffix(".tmp.pptx")
    changed = 0
    with zipfile.ZipFile(REF) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "ppt/theme/theme1.xml":
                xml = data.decode("utf-8")
                patched = patch_theme_xml(xml)
                changed = sum(1 for a, b in ((xml, patched),) if a != b)
                if check and patched != xml:
                    print("check failed: theme fonts not patched")
                    tmp.unlink(missing_ok=True)
                    return 1
                data = patched.encode("utf-8")
            zout.writestr(item, data)
    if not check:
        shutil.move(tmp, REF)
    else:
        tmp.unlink(missing_ok=True)
    # sanity: still a valid pptx readable by python-pptx
    from pptx import Presentation

    Presentation(REF)
    print(f"patch_reference_pptx: OK (theme fonts -> ea={EA_FONT}, {changed} scheme(s) rewritten)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
