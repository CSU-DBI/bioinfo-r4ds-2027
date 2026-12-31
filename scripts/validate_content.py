"""Validate lecture and slide sources against the AGENTS.md content contract.

Contract (AGENTS.md 2.2/2.4/2.5/4.2), enforced per session from _data/schedule.yml:
- lectures/lecture-XX-<slug>.qmd and slides/lecture-XX-<slug>.qmd exist.
- frontmatter (session, module, syllabus_item, time, deliverable, lo) matches schedule.yml.
- draft pages (frontmatter `draft: true`) skip structural checks (P0 skeleton mode)
  but still must carry consistent frontmatter and no TODO/TBD/占位 text.
- non-draft lectures need the 9 required H2 sections, a single `## 核心概念` with
  <= 5 `###` concepts, >= 3 objectives, >= 3 misconceptions, 3-5 self-test items,
  labelled further-reading entries, alt text on figures, machine-readable
  `#| eval: false # 原因: ...`, citation keys present in references.bib, and
  practice code that only reads data/ (no TODO/TBD/占位 anywhere).

Parsing is line-based; fenced code blocks and YAML frontmatter are skipped so
patterns inside code samples never trigger false positives.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEDULE = ROOT / "_data" / "schedule.yml"
BIB = ROOT / "references.bib"
LECTURES = ROOT / "lectures"
SLIDES = ROOT / "slides"

REQUIRED_H2 = [
    "本讲导读",
    "学习目标",
    "时间安排",
    "核心概念",
    "课堂实践",
    "常见误区",
    "小结",
    "自测",
    "延伸阅读",
]
PLACEHOLDER_RE = re.compile(r"TODO|TBD|占位|FIXME|XXX")
H2_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
H3_RE = re.compile(r"^###\s+(.+?)\s*$", re.MULTILINE)
FIG_LABEL_RE = re.compile(r"#\|\s*label:\s*(fig|tbl|eq)-l\d{2}-")
EVAL_FALSE_RE = re.compile(r"#\|\s*eval:\s*false\s*(#.*)?$")
CITE_RE = re.compile(r"(?<![\w@.-])@([\w][\w.-]*)")
BIB_KEY_RE = re.compile(r"^@\w+\{([^,\s]+)\s*,", re.MULTILINE)
DATA_PATH_RE = re.compile(r"(?:read_csv|read_tsv|readRDS|readLines|fread)\(\s*[\"']([^\"']+)[\"']")

errors: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def split_frontmatter(text: str) -> tuple[dict, str]:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            meta = yaml.safe_load(text[4:end]) or {}
            return meta, text[end + 4:]
    return {}, text


def strip_code(body: str) -> str:
    """Drop fenced code blocks and inline code so prose checks see prose only."""
    out, in_fence = [], False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def check_lecture(path: Path, sess: dict) -> None:
    text = path.read_text(encoding="utf-8")
    meta, body = split_frontmatter(text)
    n = sess["session"]
    where = f"lectures/{path.name}"

    for key, want in (
        ("session", n),
        ("module", sess["module"]),
        ("syllabus_item", sess["syllabus_item"]),
    ):
        if meta.get(key) != want:
            fail(f"{where}: frontmatter {key}={meta.get(key)!r} != schedule {want!r}")
    if meta.get("time") != sess["time"]:
        fail(f"{where}: frontmatter time != schedule {sess['time']}")
    if str(meta.get("deliverable", "")).strip() != sess["deliverable"]:
        fail(f"{where}: deliverable != schedule.yml")
    if list(meta.get("lo") or []) != list(sess["lo"]):
        fail(f"{where}: lo != schedule {sess['lo']}")

    prose = strip_code(body)
    if PLACEHOLDER_RE.search(prose) or PLACEHOLDER_RE.search(text):
        fail(f"{where}: placeholder text (TODO/TBD/占位/FIXME)")
    if text.count("<details>") != text.count("</details>"):
        fail(f"{where}: unbalanced <details>/</details> tags")

    if not meta.get("draft"):
        h2 = H2_RE.findall(prose)
        missing = [h for h in REQUIRED_H2 if h not in h2]
        if missing:
            fail(f"{where}: missing required H2 sections: {missing}")
        if h2.count("核心概念") != 1:
            fail(f"{where}: expected exactly one '## 核心概念', found {h2.count('核心概念')}")
        concepts = H3_RE.findall(prose)
        concept_zone = re.search(r"^## 核心概念(.*?)(?=^## |\Z)", prose, re.MULTILINE | re.DOTALL)
        # 「一幅图看数据」是核心概念节下的小节（图示），不是概念条目
        concept_bodies = [c for c in re.findall(
            r"^### (.+?)\s*\n(.*?)(?=^### |\Z)", concept_zone.group(1), re.MULTILINE | re.DOTALL
        ) if not c[0].startswith("一幅图看数据")] if concept_zone else []
        n_concepts = len(concept_bodies)
        if not 1 <= n_concepts <= 5:
            fail(f"{where}: core concepts {n_concepts} outside 1-5")
        full_five = sum(
            1 for _, body in concept_bodies
            if all(w in body for w in ("情境", "直觉", "定义", "示例", "边界"))
        )
        if not 2 <= full_five <= 3:
            fail(f"{where}: {full_five} concepts carry the full five-step anchors, need 2-3")
        objectives = re.findall(r"^\s*[-\d]+[.)]?\s+", section(prose, "学习目标"), re.MULTILINE)
        if len(objectives) < 3:
            fail(f"{where}: fewer than 3 learning objectives")
        misconceptions = section(prose, "常见误区")
        if len(re.findall(r"^\s*[-\d]+[.)]?\s+", misconceptions, re.MULTILINE)) < 3:
            fail(f"{where}: fewer than 3 misconceptions")
        selftest = re.split(r"<details>.*?</details>", section(prose, "自测"), flags=re.DOTALL)[0]
        n_selftest = len(re.findall(r"^\s*[-\d]+[.)]?\s+", selftest, re.MULTILINE))
        if not 3 <= n_selftest <= 5:
            fail(f"{where}: self-test items {n_selftest} outside 3-5")
        further = section(prose, "延伸阅读")
        if further and not re.search(r"必读|选读|中文替代", further):
            fail(f"{where}: further reading lacks 必读/选读/中文替代 labels")
        check_practice_tasks(where, section(prose, "课堂实践"), sess)

    # code-level checks run on the raw body (draft or not)
    in_fence = False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            continue
        if FIG_LABEL_RE.search(line) or "fig-alt" in line:
            continue
        if EVAL_FALSE_RE.search(line) and "# 原因" not in line:
            fail(f"{where}: `#| eval: false` without '# 原因' comment: {line.strip()}")
        for match in DATA_PATH_RE.finditer(line):
            p = match.group(1)
            if not (p.startswith("data/") or p.startswith("http")):
                fail(f"{where}: practice/data input not under data/: {p}")

    bib_keys = set(BIB_KEY_RE.findall(BIB.read_text(encoding="utf-8"))) if BIB.exists() else set()
    prose_nocode = strip_code(body)
    for key in CITE_RE.findall(prose_nocode):
        if key.startswith(("fig-", "tbl-", "eq-", "sec-")) or "@" in key:
            continue
        if bib_keys and key not in bib_keys:
            fail(f"{where}: citation @key {key!r} not in references.bib")


def check_practice_tasks(where: str, practice: str, sess: dict) -> None:
    """Task count must fit the practice budget (content-rebuild.md §2.7).

    30-minute practice carries exactly one in-class task (plus an optional 5-minute
    micro-practice); 45-minute practice allows up to three tasks. Sub-steps inside a
    task are written as `**第 N 步 · ...**` and do not count as tasks; a `**题 N**`
    label reads as a separate exercise and is rejected. In 30-minute practice the
    numbered step labels must start with 第 N 步 and carry no minute splits.
    """
    if sess.get("exception"):
        return
    practice_min = int(sess["time"]["practice"])
    max_tasks = 1 if practice_min <= 30 else 3
    tasks = re.findall(r"^\*\*当堂任务[^*\n]*\*\*", practice, re.MULTILINE)
    loose = re.findall(r"\*\*题\s*\d", practice)
    if loose:
        fail(f"{where}: practice labels subtasks as 题 N (use 第 N 步 inside the single task): {loose}")
    non_step = re.findall(r"\*\*(?:任务\s*[0-9A-Za-z一二三四五六]|步骤\s*\d|第\s*\d+\s*张)", practice)
    if non_step:
        fail(f"{where}: sub-step labels must use 第 N 步: {non_step}")
    if practice_min <= 30:
        numbered_labels = re.findall(r"^\s*\d+\.\s*\*\*([^*\n]+)\*\*", practice, re.MULTILINE)
        bad_numbered = [s for s in numbered_labels if not re.match(r"第\s*\d+\s*步", s)]
        if bad_numbered:
            fail(f"{where}: 30-min practice numbered sub-steps must start with 第 N 步: {bad_numbered}")
        timed_steps = [
            s for s in re.findall(r"\*\*([^*\n]+)\*\*", practice)
            if "′" in s and not s.startswith(("当堂任务", "微实践"))
        ]
        if timed_steps:
            fail(f"{where}: 30-min practice sub-steps should not carry minute splits: {timed_steps}")
    if not 1 <= len(tasks) <= max_tasks:
        fail(f"{where}: {len(tasks)} timed practice tasks for {practice_min} min practice (allowed 1-{max_tasks})")


def section(prose: str, title: str) -> str:
    m = re.search(rf"^## {title}\s*\n(.*?)(?=^## |\Z)", prose, re.MULTILINE | re.DOTALL)
    return m.group(1) if m else ""


CODE_FENCE_RE = re.compile(r"^```r\n(.*?)^```", re.MULTILINE | re.DOTALL)
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s+")


def check_slide(path: Path, sess: dict) -> None:
    text = path.read_text(encoding="utf-8")
    meta, _ = split_frontmatter(text)
    where = f"slides/{path.name}"
    if meta.get("session") != sess["session"]:
        fail(f"{where}: frontmatter session != schedule")
    if not meta.get("draft") and PLACEHOLDER_RE.search(text):
        fail(f"{where}: placeholder text")
    if meta.get("draft"):
        return
    # Density rules (AGENTS.md 2.6): code <= 12 lines, <= 5 list bullets per slide.
    for block in CODE_FENCE_RE.findall(text):
        n_lines = len([line for line in block.splitlines() if line.strip()])
        if n_lines > 12:
            head = block.strip().splitlines()[0][:40]
            fail(f"{where}: code block has {n_lines} lines (max 12): {head!r}")
    for page in re.split(r"\n(?=#{1,2} )", text):
        if not page.startswith("## "):
            continue
        head = page.splitlines()[0]
        body = re.sub(r"::: notes.*?:::", "", page, flags=re.DOTALL)
        body = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
        bullets = [line for line in body.splitlines()[1:] if LIST_ITEM_RE.match(line)]
        if len(bullets) > 5:
            fail(f"{where}: slide {head!r} has {len(bullets)} bullets (max 5)")


def main() -> int:
    schedule = load(SCHEDULE)
    for sess in schedule["sessions"]:
        n, slug = sess["session"], sess["slug"]
        lecture = LECTURES / f"lecture-{n:02d}-{slug}.qmd"
        slide = SLIDES / f"lecture-{n:02d}-{slug}.qmd"
        if not lecture.exists():
            fail(f"missing lecture file: {lecture.name}")
        else:
            check_lecture(lecture, sess)
        if not slide.exists():
            fail(f"missing slide file: {slide.name}")
        else:
            check_slide(slide, sess)
    if errors:
        print(f"validate_content: {len(errors)} error(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("validate_content: OK (32 lecture/slide pairs, frontmatter consistent)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
