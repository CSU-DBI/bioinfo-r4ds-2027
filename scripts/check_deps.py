#!/usr/bin/env python3
"""Dependency completeness guard (adopted from RBiocBook's check-deps.R).

CI 全量执行源文件（freeze 不入库）后，任何「讲义用了 DESCRIPTION 未声明的包」
都会在渲染阶段才失败。这里在渲染前快速失败：扫描全部 R 代码块与脚本的
library()/require() 调用，与 DESCRIPTION Imports 对账。

用法：python3 scripts/check_deps.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# R 包名集合与 DESCRIPTION 包名的等价写法；tidyverse 生态的隐式依赖放白名单
ALLOWED_IMPLICIT = {
    "stats", "utils", "graphics", "grDevices", "datasets", "methods", "base",  # base
    "tools", "parallel", "grid", "splines", "MASS", "lattice",
}


def declared_packages() -> set[str]:
    text = (ROOT / "DESCRIPTION").read_text()
    fields = re.findall(r"^(Imports|Depends|LinkingTo):((?:\n[ \t]+.*)+)", text, re.M)
    pkgs = set()
    for _, body in fields:
        pkgs |= {p.strip().split("(")[0] for p in body.split(",") if p.strip()}
    return {p for p in pkgs if p and p != "R"}


def used_packages() -> set[str]:
    pkgs = set()
    patterns = re.compile(r"(?:library|require)\(([A-Za-z][A-Za-z0-9.]*)\)")
    for glob in ["lectures/*.qmd", "slides/*.qmd", "R/*.R", "data-raw/*.R",
                 "scripts/*.R", "book/chapters/*.qmd", "assignments/**/*.qmd"]:
        for f in ROOT.glob(glob):
            for m in patterns.finditer(f.read_text(errors="ignore")):
                pkgs.add(m.group(1))
    return pkgs


def main() -> int:
    declared = declared_packages() | ALLOWED_IMPLICIT
    used = used_packages()
    missing = sorted(used - declared)
    if missing:
        print("check_deps: 未声明的包（加入 DESCRIPTION 或白名单）:", ", ".join(missing),
              file=sys.stderr)
        return 1
    print(f"check_deps: OK ({len(used)} packages used, all declared)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
