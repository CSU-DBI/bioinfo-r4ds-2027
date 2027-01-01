"""Validate _data/syllabus.yml against _data/schedule.yml and the official hour ledger.

Checks (fail fast, exit 1 with a report):
- schedule.yml: 32 contiguous sessions; lecture + practice = 90; practice ratio in
  [30%, 50%] for S01-S31 (S32 must carry exception: true with practice = 90);
  formal_lab sums to 720 and practice sums to 1230; deliverable non-empty;
  >= 3 LOs matching LO<session>-n; slugs unique and filename-safe; modules 1-5.
- syllabus.yml: 20 items with ids 1-20; hours sum to 64 = 48 + 16; every item's
  session_range is contiguous and each session in the range declares that item;
  item practice hours * 45 == sum of formal_lab over its sessions (per-item check,
  not only the grand total); assessment weights sum to 1.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEDULE = ROOT / "_data" / "schedule.yml"
SYLLABUS = ROOT / "_data" / "syllabus.yml"

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LO_RE = re.compile(r"^LO(\d+)-\d+$")

errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def check_schedule(data: dict) -> dict[int, dict]:
    sessions = data.get("sessions", [])
    if len(sessions) != 32:
        fail(f"schedule.yml: expected 32 sessions, found {len(sessions)}")
    seen: dict[int, dict] = {}
    slugs: set[str] = set()
    for s in sessions:
        n = s.get("session")
        if not isinstance(n, int) or not 1 <= n <= 32:
            fail(f"session {n!r}: session must be an integer in 1..32")
            continue
        if n in seen:
            fail(f"session {n}: duplicated")
        seen[n] = s
        t = s.get("time") or {}
        lecture, practice, formal = t.get("lecture"), t.get("practice"), t.get("formal_lab")
        if None in (lecture, practice, formal):
            fail(f"S{n:02d}: missing time fields")
            continue
        if lecture + practice != 90:
            fail(f"S{n:02d}: lecture({lecture}) + practice({practice}) != 90")
        if n < 32 and not 27 <= practice <= 45:
            fail(f"S{n:02d}: practice {practice} outside 30%-50% (27-45 min)")
        if n == 32:
            if not s.get("exception"):
                fail("S32: must set exception: true")
            if practice != 90 or formal != 90:
                fail(f"S32: practice/formal_lab must be 90/90, got {practice}/{formal}")
        slug = s.get("slug", "")
        if not SLUG_RE.match(slug):
            fail(f"S{n:02d}: bad slug {slug!r}")
        slugs.add(slug)
        if not str(s.get("deliverable", "")).strip():
            fail(f"S{n:02d}: empty deliverable")
        if s.get("module") not in {1, 2, 3, 4, 5}:
            fail(f"S{n:02d}: module must be 1-5")
        if not isinstance(s.get("syllabus_item"), int):
            fail(f"S{n:02d}: missing syllabus_item")
        los = s.get("lo") or []
        if len(los) < 3:
            fail(f"S{n:02d}: needs >= 3 learning objectives")
        for lo in los:
            m = LO_RE.match(str(lo))
            if not m or int(m.group(1)) != n:
                fail(f"S{n:02d}: bad LO id {lo!r}")
    missing = sorted(set(range(1, 33)) - set(seen))
    if missing:
        fail(f"missing sessions: {missing}")
    if len(slugs) != len(sessions):
        fail("duplicate slugs in schedule.yml")
    total_formal = sum(s["time"]["formal_lab"] for s in seen.values() if "time" in s)
    total_practice = sum(s["time"]["practice"] for s in seen.values() if "time" in s)
    if total_formal != 720:
        fail(f"formal_lab total {total_formal} != 720")
    if total_practice != 1230:
        fail(f"practice total {total_practice} != 1230")
    return seen


def check_syllabus(data: dict, sessions: dict[int, dict]) -> None:
    items = data.get("items", [])
    if len(items) != 20:
        fail(f"syllabus.yml: expected 20 items, found {len(items)}")
    totals = {"total": 0, "lecture": 0, "practice": 0}
    for it in items:
        i = it.get("id")
        if not isinstance(i, int) or not 1 <= i <= 20:
            fail(f"syllabus item {i!r}: id must be an integer in 1..20")
            continue
        h = it.get("hours") or {}
        total, lecture, practice = h.get("total"), h.get("lecture"), h.get("practice")
        if None in (total, lecture, practice):
            fail(f"item {i}: missing hours")
            continue
        if total != lecture + practice:
            fail(f"item {i}: hours {total} != {lecture} + {practice}")
        totals["total"] += total
        totals["lecture"] += lecture
        totals["practice"] += practice
        rng = it.get("session_range") or []
        if len(rng) != 2 or rng[0] > rng[1]:
            fail(f"item {i}: bad session_range {rng}")
            continue
        span = list(range(rng[0], rng[1] + 1))
        for n in span:
            s = sessions.get(n)
            if s is None:
                fail(f"item {i}: session S{n:02d} not found")
            elif s.get("syllabus_item") != i:
                fail(f"S{n:02d}: syllabus_item {s.get('syllabus_item')} != item id {i}")
        formal_sum = sum(
            sessions[n]["time"]["formal_lab"] for n in span if n in sessions and "time" in sessions[n]
        )
        if formal_sum != practice * 45:
            fail(f"item {i}: formal_lab {formal_sum} != practice hours {practice} * 45")
    if totals != {"total": 64, "lecture": 48, "practice": 16}:
        fail(f"syllabus hour totals {totals} != 64 = 48 + 16")
    weights = data.get("assessment") or {}
    wsum = sum(weights.values())
    if abs(wsum - 1.0) > 1e-9:
        fail(f"assessment weights sum to {wsum}, expected 1.0")


def check_alignment(sessions: dict[int, dict]) -> None:
    """Alignment matrix section 3 must mirror schedule.yml LO ids and deliverables."""
    path = ROOT / "docs" / "design" / "alignment-matrix.md"
    rows: dict[int, list[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\|\s*S\d{2}\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 5:
            fail(f"alignment-matrix: malformed row: {line[:60]}")
            continue
        rows[int(cells[0][1:])] = cells
    if set(rows) != set(sessions):
        fail(f"alignment-matrix: session rows {sorted(rows)} != schedule {sorted(sessions)}")
    for n, cells in sorted(rows.items()):
        s = sessions.get(n)
        if s is None:
            continue
        got_lo = set(re.findall(r"LO\d+-\d+", cells[3]))
        want_lo = {str(x) for x in s["lo"]}
        if got_lo != want_lo:
            fail(f"alignment-matrix S{n:02d}: LO ids {sorted(got_lo)} != schedule {sorted(want_lo)}")
        coverage = cells[4]
        if s["deliverable"] not in coverage:
            fail(f"alignment-matrix S{n:02d}: coverage cell lacks schedule deliverable {s['deliverable']!r}")
        if not re.search(r"当堂|交付|Checkpoint|A1|A2|期末|抽查|终稿", coverage):
            fail(f"alignment-matrix S{n:02d}: coverage cell has no assessment mapping")


def check_sidebar(schedule_yaml: dict, sessions: dict[int, dict]) -> None:
    """Every non-draft lecture must be in the lectures-nav sidebar; no draft lecture may be."""
    quarto = yaml.safe_load((ROOT / "_quarto.yml").read_text(encoding="utf-8"))
    sidebars = (quarto.get("website") or {}).get("sidebar") or []
    listed: set[str] = set()

    def walk(items) -> None:
        for it in items or []:
            if isinstance(it, dict):
                file = it.get("file")
                if file:
                    listed.add(str(file))
                for key in ("contents", "section", "items"):
                    walk(it.get(key))
            elif isinstance(it, str):
                listed.add(it)

    nav = next((s for s in sidebars if s.get("id") == "lectures-nav"), None)
    if nav is None:
        fail("_quarto.yml: missing lectures-nav sidebar")
        return
    walk(nav.get("contents"))
    for n, s in sorted(sessions.items()):
        path = f"lectures/lecture-{n:02d}-{s['slug']}.qmd"
        draft = (ROOT / path).exists() and "draft: true" in (ROOT / path).read_text(
            encoding="utf-8", errors="replace"
        )[:400]
        if draft and path in listed:
            fail(f"sidebar lists draft lecture {path}")
        if not draft and path not in listed:
            fail(f"non-draft lecture {path} missing from lectures-nav sidebar")


def main() -> int:
    schedule = load(SCHEDULE)
    syllabus = load(SYLLABUS)
    seen = check_schedule(schedule)
    check_syllabus(syllabus, seen)
    check_alignment(seen)
    check_sidebar(schedule, seen)
    if errors:
        print(f"validate_curriculum: {len(errors)} error(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("validate_curriculum: OK (32 sessions, 20 items, 64 = 48 + 16 h, formal_lab 720', alignment LO/deliverables mirrored)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
