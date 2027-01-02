#!/usr/bin/env python3
"""Validate the A1/A2 variant libraries against their datasets and rules.

Checks:
- row counts, IDs, track distribution and required columns;
- Track B (A1) uses only the one-predictor expression_age.csv with simple regression;
- Track A (A1) perturbations hit rows complete on outcome + model predictors, so
  the fitted model sample size actually changes;
- Track C (A1) has nine distinct simulation designs, not seed-only copies;
- Track B (A2) uses the larger interval dataset with a functional_class column;
- Track D (A2) maps the four variants to four distinct candidate papers;
- locally referenced data files exist under data/.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
A1 = ROOT / "assignments" / "variants" / "variants-a1.csv"
A2 = ROOT / "assignments" / "variants" / "variants-a2.csv"

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def check_common(rows: list[dict[str, str]], name: str, expected: dict[str, int]) -> None:
    require(len(rows) == sum(expected.values()), f"{name}: expected {sum(expected.values())} rows, got {len(rows)}")
    ids = [row.get("variant_id", "") for row in rows]
    require(len(ids) == len(set(ids)), f"{name}: duplicate variant IDs")
    require(all(ids), f"{name}: empty variant ID")
    counts = Counter(row.get("track", "").split()[0] for row in rows)
    for track, n in expected.items():
        require(counts.get(track) == n, f"{name}: track {track} expected {n}, got {counts.get(track)}")
    for row in rows:
        for key in ("dataset", "slice_rule", "question", "required_methods", "perturbation"):
            require(bool(row.get(key, "").strip()), f"{name}: {row.get('variant_id')} empty {key}")


def to_float(value: str) -> float | None:
    value = (value or "").strip()
    if not value or value.upper() in {"NA", "NAN"}:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def check_a1() -> None:
    rows = read_csv(A1)
    check_common(rows, "variants-a1.csv", {"A": 9, "B": 9, "C": 9, "D": 9})

    # Track B: expression_age.csv has one predictor only.
    expr_cols = next(csv.reader((ROOT / "data" / "expression_age.csv").open(encoding="utf-8")))
    require(expr_cols == ["sample_id", "age", "gene_expr"], f"A1 Track B: unexpected expression_age.csv columns {expr_cols}")
    for row in rows:
        if row["track"].startswith("B"):
            methods = row["required_methods"]
            require("简单线性回归" in methods, f"A1 {row['variant_id']}: Track B must use 简单线性回归")
            require("多元回归" not in methods, f"A1 {row['variant_id']}: Track B cannot use 多元回归 (one predictor)")

    # Track A: parse outcome and adjust = ...; perturbations must reduce model n.
    pheno = read_csv(ROOT / "data" / "pheno_clean.csv")
    pheno_by_id = {row["SampleID"]: row for row in pheno}
    for row in rows:
        if not row["track"].startswith("A"):
            continue
        vid = row["variant_id"]
        outcome_match = re.search(r"\b(SBP|HbA1c)\b", row["question"])
        adjust_match = re.search(r"线性模型\s*adjust\s*=\s*([A-Za-z]+(?:\s*\+\s*[A-Za-z]+)*)", row["required_methods"])
        require(outcome_match is not None, f"A1 {vid}: cannot parse outcome from question")
        require(adjust_match is not None, f"A1 {vid}: cannot parse adjust = ... from required_methods")
        if not outcome_match or not adjust_match:
            continue
        outcome = outcome_match.group(1)
        predictors = [p.strip() for p in adjust_match.group(1).split("+")]
        perturbed = re.findall(r"(P\d{2})\s+(Age|BMI|HbA1c|SBP|Smoking)", row["slice_rule"])
        require(bool(perturbed), f"A1 {vid}: cannot parse perturbed rows/variables from slice_rule")
        for pid, var in perturbed:
            require(pid in pheno_by_id, f"A1 {vid}: perturbed row {pid} not in pheno_clean.csv")
            require(var == outcome or var in predictors, f"A1 {vid}: perturbation {var} is outside model ({outcome} ~ {predictors})")
            if pid in pheno_by_id and (var == outcome or var in predictors):
                target = pheno_by_id[pid]
                require(to_float(target.get(var, "")) is not None, f"A1 {vid}: {pid} {var} is already missing")

        def is_present(r: dict[str, str], key: str) -> bool:
            value = (r.get(key) or "").strip()
            return bool(value) and value.upper() not in {"NA", "NAN"}

        def complete_count(rows_data: list[dict[str, str]]) -> int:
            return sum(
                1
                for r in rows_data
                if is_present(r, outcome) and all(is_present(r, p) for p in predictors)
            )

        baseline_n = complete_count(pheno)
        mutated = []
        for r in pheno:
            r = dict(r)
            for pid, var in perturbed:
                if r["SampleID"] == pid:
                    r[var] = "NA"
            mutated.append(r)
        perturbed_n = complete_count(mutated)
        require(perturbed_n < baseline_n, f"A1 {vid}: perturbation does not change model n ({baseline_n} -> {perturbed_n})")

    # Track C: designs must differ beyond set.seed.
    c_rows = [row for row in rows if row["track"].startswith("C")]
    designs = []
    for row in c_rows:
        without_seed = re.sub(r"\bseed\s*=\s*\d+\s*[；;]\s*", "", row["slice_rule"])
        designs.append((without_seed, row["question"]))
    require(len(set(designs)) == len(c_rows), "A1 Track C: seed-only duplicate designs remain")

    # Track D: the false uniqueness claim must not reappear.
    for row in rows:
        if row["track"].startswith("D"):
            require("唯一的多因素" not in row["perturbation"], f"A1 {row['variant_id']}: false uniqueness claim")


def check_a2() -> None:
    rows = read_csv(A2)
    check_common(rows, "variants-a2.csv", {"A": 4, "B": 4, "C": 4, "D": 4, "E": 2})

    # Track B: larger interval dataset with functional_class categories.
    for row in rows:
        if row["track"].startswith("B"):
            require("chip_peaks_a2.csv" in row["dataset"] and "gene_model_a2.csv" in row["dataset"],
                    f"A2 {row['variant_id']}: Track B must use chip_peaks_a2.csv + gene_model_a2.csv")
    gene_path = ROOT / "data" / "gene_model_a2.csv"
    peak_path = ROOT / "data" / "chip_peaks_a2.csv"
    require(gene_path.exists() and peak_path.exists(), "A2 Track B: missing chip_peaks_a2.csv / gene_model_a2.csv")
    if gene_path.exists() and peak_path.exists():
        genes = read_csv(gene_path)
        peaks = read_csv(peak_path)
        require(len(genes) >= 200, f"A2 Track B: gene_model_a2.csv too small ({len(genes)} genes)")
        require(len(peaks) >= 50, f"A2 Track B: chip_peaks_a2.csv too small ({len(peaks)} peaks)")
        require("functional_class" in genes[0], "A2 Track B: gene_model_a2.csv lacks functional_class")
        require(all(row.get("functional_class") for row in genes), "A2 Track B: empty functional_class")
        require(len({row["functional_class"] for row in genes}) >= 3, "A2 Track B: fewer than 3 functional classes")

    # Track D: four variants -> four distinct candidates.
    candidates = []
    for row in rows:
        if row["track"].startswith("D"):
            match = re.search(r"候选文献\s*(\d+)", row["slice_rule"])
            require(match is not None, f"A2 {row['variant_id']}: cannot parse candidate number")
            if match:
                candidates.append(match.group(1))
    require(candidates == ["1", "2", "3", "4"], f"A2 Track D: candidates must be 1..4 once each, got {candidates}")

    # Local data files referenced by variants must exist.
    local_files = set()
    for row in rows:
        for name in re.findall(r"[\w.-]+\.(?:csv|tsv|maf\.gz)", row["dataset"]):
            local_files.add(name)
    for name in sorted(local_files):
        require((ROOT / "data" / name).exists(), f"variant dataset not found: data/{name}")


def main() -> int:
    check_a1()
    check_a2()
    if errors:
        for err in errors:
            print(f"check_variants: ERROR: {err}", file=sys.stderr)
        return 1
    print("check_variants: OK (54 variants; data/method/perturbation/candidate checks passed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
