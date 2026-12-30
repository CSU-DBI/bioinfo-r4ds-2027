"""Rebuild assets/slides/reference.pptx: fonts, school logo, background accents.

设计目标（2026-12-30 负责人指令）：
- 字体常用、跨平台渲染稳：标题/正文拉丁 = Arial，中文 = Microsoft YaHei
  （macOS 自动回退 PingFang SC），代码 = Consolas（otherStyle，与正文分字体）；
- 校徽（assets/img/csu_logo.png，来自 WangLabCSU/courses/logo）注入母版：
  右上角全程可见；母版顶部中南红细带 + 底部纸灰线；
- 版式名保持不变（postrender 校验依赖 'Title Slide' 等名称）。

Run:  python3 scripts/build_reference_pptx.py [--check]
幂等：重复执行产出相同文件。
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "assets" / "slides" / "reference.pptx"
LOGO = ROOT / "assets" / "img" / "csu_logo.png"
LOGO_NAME = "ppt/media/csu_logo.png"

SW_EMU = 9144000                    # 模板宽 10 in
LOGO_W = int(Inches(1.15))
LOGO_H = int(Inches(1.15) * 68 / 250)
BAND_H = int(Inches(0.055))
FOOT_H = int(Inches(0.03))
SLIDE_H_EMU = int(Inches(5.62))


def patch_theme() -> None:
    """沿用 P0 主题补丁：拉丁 Arial + 中文 YaHei。"""
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "patch_reference_pptx.py")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr, file=sys.stderr)
        raise SystemExit(1)
    print(r.stdout.strip())


def patch_code_font() -> None:
    """代码字体：otherStyle 的 latin 从 +mn-lt 换成 Consolas。

    pandoc 的代码块落在普通文本框，继承母版 otherStyle——与正文
    （占位符 → bodyStyle → Arial/YaHei）明确分字体。
    """
    with zipfile.ZipFile(REF) as z:
        xml = z.read("ppt/slideMasters/slideMaster1.xml").decode("utf-8")
    m = re.search(r"<p:otherStyle>(.*?)</p:otherStyle>", xml, re.S)
    if m and 'typeface="Consolas"' not in m.group(1):
        seg = m.group(1).replace('typeface="+mn-lt"', 'typeface="Consolas"')
        xml = xml.replace(m.group(0), f"<p:otherStyle>{seg}</p:otherStyle>")
        _rewrite_zip({"ppt/slideMasters/slideMaster1.xml": xml.encode("utf-8")})
    print("code font: otherStyle latin -> Consolas")


def inject_master() -> None:
    """母版 XML 注入校徽 + 中南红顶带（母版形状全局生效，版式名不动）。"""
    with zipfile.ZipFile(REF) as z:
        names = z.namelist()
        master = z.read("ppt/slideMasters/slideMaster1.xml").decode("utf-8")
        rels = z.read("ppt/slideMasters/_rels/slideMaster1.xml.rels").decode("utf-8")
        ct = z.read("[Content_Types].xml").decode("utf-8")
    if LOGO_NAME in names:
        print("master already carries logo/band — skip")
        return

    existing = re.findall(r'Id="rId(\d+)"', rels)
    rid = f"rId{max(int(x) for x in existing) + 1}"
    if 'Extension="png"' not in ct:
        ct = ct.replace("</Types>", '<Default Extension="png" ContentType="image/png"/></Types>')
    rels = rels.replace(
        "</Relationships>",
        f'<Relationship Id="{rid}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
        'Target="../media/csu_logo.png"/></Relationships>')

    logo_x = SW_EMU - LOGO_W - int(Inches(0.35))
    band = (
        '<p:sp><p:nvSpPr><p:cNvPr id="9001" name="r4ds_csu_band"/>'
        '<p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>'
        f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{SW_EMU}" cy="{BAND_H}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        '<a:solidFill><a:srgbClr val="8A1C2B"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr></p:sp>'
        '<p:sp><p:nvSpPr><p:cNvPr id="9002" name="r4ds_csu_footline"/>'
        '<p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>'
        f'<a:xfrm><a:off x="0" y="{SLIDE_H_EMU - FOOT_H}"/><a:ext cx="{SW_EMU}" cy="{FOOT_H}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        '<a:solidFill><a:srgbClr val="D8D4CC"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr></p:sp>'
    )
    pic = (
        '<p:pic><p:nvPicPr><p:cNvPr id="9003" name="r4ds_csu_logo"/>'
        '<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
        f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
        f'<p:spPr><a:xfrm><a:off x="{logo_x}" y="{int(Inches(0.18))}"/>'
        f'<a:ext cx="{LOGO_W}" cy="{LOGO_H}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
    )
    master = master.replace("</p:spTree>", band + pic + "</p:spTree>")

    _rewrite_zip({
        "ppt/slideMasters/slideMaster1.xml": master.encode("utf-8"),
        "ppt/slideMasters/_rels/slideMaster1.xml.rels": rels.encode("utf-8"),
        "[Content_Types].xml": ct.encode("utf-8"),
    }, add={LOGO_NAME: LOGO.read_bytes()})
    print("master injected: csu logo + crimson band")


def _rewrite_zip(updates: dict[str, bytes], add: dict[str, bytes] | None = None) -> None:
    tmp = REF.with_suffix(".tmp.pptx")
    with zipfile.ZipFile(REF) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = updates.get(item.filename)
            zout.writestr(item, data if data is not None else zin.read(item.filename))
        for name, blob in (add or {}).items():
            zout.writestr(name, blob)
    shutil.move(tmp, REF)


def check() -> int:
    from pptx import Presentation
    with zipfile.ZipFile(REF) as z:
        media = [n for n in z.namelist() if n.startswith("ppt/media/")]
        master = z.read("ppt/slideMasters/slideMaster1.xml").decode("utf-8")
        other = re.search(r"<p:otherStyle>(.*?)</p:otherStyle>", master, re.S)
    prs = Presentation(str(REF))
    layout_names = [l.name for l in prs.slide_layouts]
    ok = (
        len(media) >= 1
        and "r4ds_csu_logo" in master
        and other is not None and 'typeface="Consolas"' in other.group(1)
        and layout_names[0] == "Title Slide"
    )
    print(f"build_reference: media={len(media)}, Consolas={'yes' if ok else 'NO'}, "
          f"layouts={len(layout_names)}")
    return 0 if ok else 1


def main() -> int:
    patch_theme()
    patch_code_font()
    inject_master()
    return check()


if __name__ == "__main__":
    sys.exit(main())
