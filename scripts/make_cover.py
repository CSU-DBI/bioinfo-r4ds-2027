#!/usr/bin/env python3
"""生成书籍 EPUB 封面图 book/cover.png（1600×2400）。

与 PDF 版封面同一套「学术期刊」视觉：纸色底、墨色 + 中南红竖条、校徽、衬线大标题。
依赖 Pillow。字体按平台依次尝试（macOS Songti/Hiragino → Linux Noto CJK）。

用法：python3 scripts/make_cover.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "book" / "cover.png"
LOGO = ROOT / "assets" / "img" / "csu_logo.png"

W, H = 1600, 2400
SERIF_CANDIDATES = [
    ("/System/Library/Fonts/Supplemental/Songti.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 0),
]
SANS_CANDIDATES = [
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
    ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
]


def pick_font(candidates: list[tuple[str, int]], size: int) -> ImageFont.FreeTypeFont:
    for path, idx in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size, index=idx)
            except OSError:
                continue
    raise SystemExit("make_cover: no usable font found")


def draw_centered(draw: ImageDraw.ImageDraw, y: int, text: str, font, fill) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    x = (W - (bbox[2] - bbox[0])) // 2 - bbox[0]
    draw.text((x, y), text, font=font, fill=fill)
    return y + (bbox[3] - bbox[1])


def main() -> int:
    img = Image.new("RGB", (W, H), "#faf8f4")
    draw = ImageDraw.Draw(img)
    ink, crimson, muted = "#1e1e1c", "#8a1c2b", "#6b6a66"

    # 左右色条（与 PDF 封面一致）
    draw.rectangle([0, 0, 56, H], fill=ink)
    draw.rectangle([W - 18, 0, W, H], fill=crimson)

    # 校徽
    logo = Image.open(LOGO).convert("RGBA")
    lw = 460
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo, ((W - lw) // 2, 210), logo)

    draw_centered(draw, 400, "中南大学 · 生物医学信息系", pick_font(SANS_CANDIDATES, 44), muted)

    # 标题区
    draw.rectangle([(W - 300) // 2, 760, (W + 300) // 2, 772], fill=crimson)
    draw_centered(draw, 830, "R语言数据分析", pick_font(SERIF_CANDIDATES, 168), ink)
    draw_centered(draw, 1060, "概念解构与实例驱动的", pick_font(SANS_CANDIDATES, 60), "#464541")
    draw_centered(draw, 1140, "生物医学数据分析", pick_font(SANS_CANDIDATES, 60), "#464541")

    # 底部
    draw.line([(W - 620) // 2, 1880, (W + 620) // 2, 1880], fill="#b9b7b1", width=2)
    draw_centered(draw, 1935, "王诗翔", pick_font(SERIF_CANDIDATES, 72), ink)
    draw_centered(draw, 2050, "课程编号 280520Z10 · 2027 年春季学期 · 电子版",
                  pick_font(SANS_CANDIDATES, 36), muted)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"make_cover: wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
