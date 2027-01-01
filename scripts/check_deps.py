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
    fields = re.findall(r"^(Imports|Depends|LinkingTo|Suggests):((?:\n[ \t]+.*)+)", text, re.M)
    pkgs = set()
    for _, body in fields:
        pkgs |= {p.strip().split("(")[0] for p in body.split(",") if p.strip()}
    return {p for p in pkgs if p and p != "R"}


def r_chunks(path: Path) -> list[str]:
    """Executable or display R code only: fenced R chunks in qmd, whole file for .R."""
    text = path.read_text(errors="ignore")
    if path.suffix == ".R":
        return [text]
    chunks = re.findall(r"```\{r[^}]*\}\n(.*?)```", text, re.DOTALL)
    if path.parent.name == "slides":
        chunks += re.findall(r"^```r\n(.*?)^```", text, re.DOTALL | re.MULTILINE)
    return chunks


ALL_SOURCES = ["lectures/*.qmd", "slides/*.qmd", "R/*.R", "data-raw/*.R",
               "scripts/*.R", "book/chapters/*.qmd", "assignments/**/*.qmd",
               "modules/*.qmd", "guides/*.qmd", "*.qmd"]
STUDENT_SOURCES = ["lectures/*.qmd", "slides/*.qmd", "assignments/**/*.qmd"]


def used_packages(globs: list[str]) -> set[str]:
    pkgs = set()
    patterns = re.compile(r"(?:library|require)\(([A-Za-z][A-Za-z0-9.]*)\)")
    ns_pattern = re.compile(r"(?<![A-Za-z0-9_.:])([A-Za-z][A-Za-z0-9.]*)::(?!:)")
    for glob in globs:
        for f in ROOT.glob(glob):
            for code in r_chunks(f):
                for m in patterns.finditer(code):
                    pkgs.add(m.group(1))
                for m in ns_pattern.finditer(code):
                    pkgs.add(m.group(1))
    return pkgs


PREINSTALL_SOURCES = ["guides/setup.qmd", "lectures/lecture-01-r-and-rstudio.qmd"]


def preinstall_packages() -> tuple[set[str], list[str]]:
    """Read cran_pkgs / bioc_pkgs from the two preinstall scripts; flag drift."""
    script = re.compile(
        r"cran_pkgs <- c\((.*?)\)\s*\nbioc_pkgs <- c\((.*?)\)", re.S)
    lists, mismatches = {}, []
    for src in PREINSTALL_SOURCES:
        m = script.search((ROOT / src).read_text())
        if not m:
            mismatches.append(f"{src}: 找不到预装包列表")
            continue
        lists[src] = (set(re.findall(r'"([^"]+)"', m.group(1))),
                      set(re.findall(r'"([^"]+)"', m.group(2))))
    if len(lists) == len(PREINSTALL_SOURCES):
        first = lists[PREINSTALL_SOURCES[0]]
        for src in PREINSTALL_SOURCES[1:]:
            if lists[src] != first:
                diff = (first ^ lists[src])
                mismatches.append(f"{PREINSTALL_SOURCES[0]} 与 {src} 预装列表不一致: "
                                  + ", ".join(sorted(diff)))
        if not mismatches:
            combined = (first[0] | first[1]) | ALLOWED_IMPLICIT
            return combined, mismatches
    return set(), mismatches


def main() -> int:
    declared = declared_packages() | ALLOWED_IMPLICIT
    used = used_packages(ALL_SOURCES)
    student_used = used_packages(STUDENT_SOURCES)
    missing = sorted(used - declared)
    problems = []
    if missing:
        problems.append("未在 DESCRIPTION 声明的包: " + ", ".join(missing))
    preinstall, drift = preinstall_packages()
    problems.extend(drift)
    if preinstall:
        outside = sorted(student_used - preinstall - {"BiocManager"})
        if outside:
            problems.append("讲义/作业用到的包未列入第 0 讲/第 1 讲预装清单: " + ", ".join(outside))
    if problems:
        for line in problems:
            print("check_deps: " + line, file=sys.stderr)
        return 1
    print(f"check_deps: OK ({len(used)} packages used, all declared and preinstalled)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
