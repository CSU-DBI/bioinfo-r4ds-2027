#!/usr/bin/env python3
"""Generate the lectures-nav sidebar in _quarto.yml from _data/schedule.yml.

导航是内容事实源（schedule.yml）的派生物，不允许手工维护：
- 默认模式：重新生成并写回 _quarto.yml 的 sidebar 段（navbar 部分不动）。
- --check：生成结果与现文件不一致时退出 1（CI / make check 用）。

用法：python3 scripts/gen_nav.py [--check]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
QUARTO = ROOT / "_quarto.yml"
SCHEDULE = ROOT / "_data" / "schedule.yml"
MODULES = ROOT / "modules"

SIDEBAR_HEAD = """  sidebar:
    - id: lectures-nav
      title: "讲义目录"
      style: docked
"""


def module_names() -> dict[int, str]:
    """module 编号 → 「M{n} · 短名」；短名取自模块页标题（去「模块 n ·」前缀）。"""
    names: dict[int, str] = {}
    for f in sorted(MODULES.glob("module-*.qmd")):
        num = int(re.match(r"module-(\d+)-", f.name).group(1))
        title = re.search(r'^title: "(.+?)"', f.read_text(), re.M).group(1)
        short = re.sub(r"^模块\s*M?\d+\s*·\s*", "", title)
        names[num] = f"M{num} · {short}"
    return names


def build_sidebar() -> str:
    sessions = yaml.safe_load(SCHEDULE.read_text())["sessions"]
    names = module_names()
    by_module: dict[int, list] = {}
    for s in sessions:
        by_module.setdefault(s["module"], []).append(s)

    lines = [SIDEBAR_HEAD]
    lines.append("      # 本段由 scripts/gen_nav.py 从 _data/schedule.yml 生成，勿手工编辑")
    lines.append("      contents:")
    for m in sorted(by_module):
        lines.append(f'        - text: "{names[m]}"')
        lines.append("          contents:")
        for s in by_module[m]:
            lines.append(f"            - lectures/lecture-{s['session']:02d}-{s['slug']}.qmd")
    return "\n".join(lines) + "\n"


def main() -> int:
    check = "--check" in sys.argv
    text = QUARTO.read_text()
    # sidebar 段的替换范围止于下一个顶层键（如 format:）——不能吞掉文件尾的其他配置
    m = re.search(r"^  sidebar:\n(?:^(?!  \w|\S).*\n)*", text, re.M)
    if not m:
        print("gen_nav: sidebar section not found", file=sys.stderr)
        return 1
    generated = build_sidebar()
    current = text[m.start():m.end()]
    if check:
        if current == generated:
            print("gen_nav: OK (sidebar in sync with schedule.yml)")
            return 0
        print("gen_nav: MISMATCH — run `make nav` to regenerate", file=sys.stderr)
        return 1
    QUARTO.write_text(text[: m.start()] + generated + text[m.end():])
    print("gen_nav: sidebar regenerated from schedule.yml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
