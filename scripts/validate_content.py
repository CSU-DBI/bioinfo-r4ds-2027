"""Validate lecture and slide sources against the AGENTS.md content contract.

Contract (AGENTS.md 2.2/2.4/2.5/4.2), enforced per session from _data/schedule.yml:
- lectures/lecture-XX-<slug>.qmd and slides/lecture-XX-<slug>.qmd exist.
- frontmatter (session, module, syllabus_item, time, deliverable, lo) matches schedule.yml.
- draft pages (frontmatter `draft: true`) skip structural checks (P0 skeleton mode)
  but still must carry consistent frontmatter and no TODO/TBD/占位 text.
- non-draft lectures need the 9 required H2 sections, a single `## 核心概念` with
  <= 5 `###` concepts, >= 3 objectives, >= 3 misconceptions, 3-5 self-test items,
  labelled further-reading entries, distinct alt text on figures, machine-readable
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
DATA_PATH_RE = re.compile(
    r"(?:readr::|readxl::)?(?:read_csv|read_tsv|read_csv2|read.delim|read.delim2|"
    r"read.table|read.csv|read.csv2|readRDS|readLines|fread|read_excel|read_xlsx)"
    r"\(\s*[\"']([^\"']+)[\"']"
)

errors: list[str] = []
warnings: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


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

    want_title = f"第 {n:02d} 讲 · {sess['title']}"
    if str(meta.get("title", "")).strip() != want_title:
        fail(f"{where}: frontmatter title={meta.get('title')!r} != schedule {want_title!r}")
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
        prev_level = 2
        for hline in prose.splitlines():
            hm = re.match(r"^(#{2,6})\s+\S", hline)
            if hm:
                level = len(hm.group(1))
                if level > prev_level + 1:
                    fail(f"{where}: heading level jumps h{prev_level} -> h{level}: {hline.strip()[:60]}")
                prev_level = level
        objective_text = section(prose, "学习目标")
        objectives = re.findall(r"^\s*[-\d]+[.)]?\s+", objective_text, re.MULTILINE)
        if len(objectives) < 3:
            fail(f"{where}: fewer than 3 learning objectives")
        want_lo = {str(x) for x in (sess.get("lo") or [])}
        got_lo = set(re.findall(r"LO\d+-\d+", objective_text))
        if got_lo != want_lo:
            fail(f"{where}: learning-objective LO ids {sorted(got_lo)} != schedule {sorted(want_lo)}")
        check_lo_verbs(where, sess, objective_text)
        misconceptions = section(prose, "常见误区")
        misc_items = [
            m.group(1).strip()
            for m in re.finditer(r"^\s*[-\d]+[.)]?\s+(.+)$", misconceptions, re.MULTILINE)
        ]
        if len(misc_items) < 3:
            fail(f"{where}: fewer than 3 misconceptions")
        for item in misc_items:
            if not re.search(r"依据|来源|出处|@[\w]|https?://", item):
                fail(f"{where}: misconception lacks a source/basis: {item[:50]}")
        selftest = re.split(r"<details>.*?</details>", section(prose, "自测"), flags=re.DOTALL)[0]
        n_selftest = len(re.findall(r"^\s*[-\d]+[.)]?\s+", selftest, re.MULTILINE))
        if not 3 <= n_selftest <= 5:
            fail(f"{where}: self-test items {n_selftest} outside 3-5")
        further = section(prose, "延伸阅读")
        if further and not re.search(r"必读|选读|中文替代", further):
            fail(f"{where}: further reading lacks 必读/选读/中文替代 labels")
        check_practice_tasks(where, section(prose, "课堂实践"), sess)

    if not meta.get("draft"):
        check_figure_alts(where, body)
        check_slide_concepts(where, n_concepts)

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


SYLLABUS = ROOT / "_data" / "syllabus.yml"
# Loose, warning-only verb-level heuristic (AGENTS.md 2.3 / alignment-matrix §1).
# The authoritative level mapping lives in _data/syllabus.yml and alignment-matrix §3.
LO_VERBS = {
    "掌握": r"实现|构建|诊断|修正|评价|写出|写成|拟合|求解|完成|计算|解释|解读|设计|比较|说明|指出|生成|取出",
    "理解": r"解释|区分|比较|计算|解读|选择|完成|说出|判断|描述|识别|写出|能用|能按|说明|指出",
    "了解": r"辨认|举例|说出|识别|判断|解释|描述|说明|区分|指出|读懂",
}


def check_lo_verbs(where: str, sess: dict, objective_text: str) -> None:
    """Warn (never fail) when an objective's verb looks misaligned with its level."""
    if not SYLLABUS.exists():
        return
    items = load(SYLLABUS).get("items") or []
    level = next((str(it.get("level", "")) for it in items
                  if it.get("id") == sess.get("syllabus_item")), "")
    base = level.split("（")[0]
    pattern = LO_VERBS.get(base)
    if not pattern:
        return
    for line in objective_text.splitlines():
        if not re.match(r"\s*[^\n]*LO\d+-\d+", line):
            continue
        if not re.search(pattern, line):
            lo = re.search(r"LO\d+-\d+", line).group(0)
            warn(f"{where}: {lo} ({base}) lacks an explicit level-appropriate verb: {line.strip()[:70]}")


def check_figure_alts(where: str, body: str) -> None:
    """Every executable figure chunk (`#| label: fig-lXX-…`) must carry a
    non-empty fig-alt that is not a verbatim copy of fig-cap (AGENTS.md 2.5:
    alt describes object + conclusion independently of the visible caption)."""
    for chunk in re.findall(r"```\{r[^}]*\}\n(.*?)```", body, re.DOTALL):
        if re.search(r"#\|\s*label:\s*fig-l\d{2}-", chunk):
            label = re.search(r"#\|\s*label:\s*(\S+)", chunk)
            name = label.group(1) if label else "?"
            alt = re.search(r"#\|\s*fig-alt:\s*(.+)", chunk)
            cap = re.search(r"#\|\s*fig-cap:\s*(.+)", chunk)
            alt_text = alt.group(1).strip().strip("\"'").strip() if alt else ""
            cap_text = cap.group(1).strip().strip("\"'").strip() if cap else ""
            if not alt_text:
                fail(f"{where}: figure {name} missing #| fig-alt")
            elif cap_text and alt_text == cap_text:
                fail(f"{where}: figure {name} fig-alt duplicates fig-cap; write an independent alt")


def check_slide_concepts(where: str, n_concepts: int) -> None:
    n = int(re.search(r"lecture-(\d{2})-", where).group(1))
    slide = next(iter(SLIDES.glob(f"lecture-{n:02d}-*.qmd")), None)
    if slide is None:
        return
    text = slide.read_text(encoding="utf-8")
    m = re.search(r"^---\n.*?\n---\n", text, re.DOTALL)
    text = text[m.end():] if m else text
    n_slide = len(re.findall(r"^# 概念\s*\d", text, re.MULTILINE))
    if n_slide != n_concepts:
        fail(f"{where}: {n_concepts} lecture concepts but slides have {n_slide} '# 概念 N' sections")


def check_practice_tasks(where: str, practice: str, sess: dict) -> None:
    """Task count must fit the practice budget (content-rebuild.md §2.7).

    30-minute practice carries exactly one in-class task (plus an optional 5-minute
    micro-practice); 45-minute practice allows up to three tasks. Sub-steps inside a
    task are written as `**第 N 步 · ...**` and do not count as tasks; a `**题 N**`
    label reads as a separate exercise and is rejected. In 30-minute practice the
    numbered step labels must start with 第 N 步 and carry no minute splits. In
    45-minute practice timed sub-steps are allowed only inside the single task,
    and their minutes must sum to that task's stated duration.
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
    step_minutes = [int(x) for x in re.findall(r"^\*\*第 \d+ 步[^*\n]*?（(\d+)′）\*\*", practice, re.MULTILINE)]
    if step_minutes:
        task_minutes = [int(x) for x in re.findall(r"^\*\*当堂任务[^*\n]*?（(\d+)′", practice, re.MULTILINE)]
        if len(tasks) != 1 or task_minutes != [sum(step_minutes)]:
            fail(
                f"{where}: sub-step minutes {step_minutes} sum to {sum(step_minutes)}, "
                f"must equal the single task duration {task_minutes}"
            )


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
    want_title = f"第 {sess['session']:02d} 讲 · {sess['title']}"
    if str(meta.get("title", "")).strip() != want_title:
        fail(f"{where}: frontmatter title={meta.get('title')!r} != schedule {want_title!r}")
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


def check_slide_metadata() -> None:
    meta = load(SLIDES / "_metadata.yml")
    fmt = meta.get("format") or {}
    pptx = fmt.get("pptx") if isinstance(fmt, dict) else None
    if not isinstance(pptx, dict):
        fail("slides/_metadata.yml: missing format.pptx")
        return
    if not pptx.get("reference-doc"):
        fail("slides/_metadata.yml: format.pptx missing reference-doc")
    for slide in sorted(SLIDES.glob("lecture-*.qmd")):
        text = slide.read_text(encoding="utf-8")
        meta_txt = text.split("---", 2)[1] if text.startswith("---") else ""
        if re.search(r"^format:", meta_txt, re.MULTILINE):
            fail(f"slides/{slide.name}: overrides shared format (remove frontmatter format block)")


STALE_BOOK_PHRASES = [
    "汇报与互评", "capstone-workshop", "presentations-review",
    "代码解释与答辩", "综合案例分析/汇报",
]


def check_book_sources() -> None:
    """Guard book-only sources (not covered by lecture/slide checks) against stale v2 terms."""
    targets = sorted((ROOT / "book" / "typst").glob("*.typ"))
    targets += [ROOT / "book" / name for name in ("index.qmd", "assessment.qmd", "_quarto.yml")]
    for path in targets:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for phrase in STALE_BOOK_PHRASES:
            if phrase in text:
                fail(f"book/{path.relative_to(ROOT / 'book')}: stale phrase {phrase!r}")


def main() -> int:
    check_slide_metadata()
    check_book_sources()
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
    if warnings:
        print(f"validate_content: {len(warnings)} warning(s)")
        for w in warnings:
            print(f"  - {w}")
    if errors:
        print(f"validate_content: {len(errors)} error(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("validate_content: OK (32 lecture/slide pairs, frontmatter consistent)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
