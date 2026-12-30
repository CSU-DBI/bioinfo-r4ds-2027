#!/usr/bin/env python3
"""Emit the subagent brief for rebuilding one session's handout + slide deck.

Usage:
    python3 docs/design/rebuild-brief.py 04 [05 ...]

Reads _data/schedule.yml and docs/design/alignment-matrix.md so frontmatter
values, learning-objective wording and neighbour titles stay in sync with the
schedule. The brief is the prompt handed to one general-purpose subagent; the
main loop reviews and commits the result. Spec: docs/design/content-rebuild.md
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_sessions() -> list[dict]:
    data = yaml.safe_load((ROOT / "_data/schedule.yml").read_text(encoding="utf8"))
    return data["sessions"]


def load_los() -> dict[str, list[str]]:
    """Map 'S02' -> ['LO2-1 …', 'LO2-2 …', ...] from the alignment matrix."""
    text = (ROOT / "docs/design/alignment-matrix.md").read_text(encoding="utf8")
    out: dict[str, list[str]] = {}
    for line in text.splitlines():
        m = re.match(r"\|\s*(S\d{2})\s*\|", line)
        if not m:
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) < 4:
            continue
        items = re.findall(r"(LO\d+-\d+.*?)(?=LO\d+-\d+|$)", cols[3])
        out[m.group(1)] = [it.strip().rstrip("；。") for it in items if it.strip()]
    return out


TEMPLATE = """你负责重构《R语言数据分析》第 %%NN%% 讲（S%%NN%%，slug: %%SLUG%%）的讲义 + 幻灯片。仓库 /Users/wsx/Documents/GitHub/bioinfo-r4ds-2027（cwd 即仓库根，路径一律相对仓库根）。

【背景与效率铁律】之前有代理花了 100 分钟只调研 0 写入，最后被终止。你必须在 10 分钟内完成第一次 Write，总工具调用 ≤ 40 次。
- 绝不 Read 任何图片/PDF/PPTX/PNG（base64 会撑爆上下文导致每轮延迟 10 分钟）。也不要截图。
- 只改这 4 个文件：lectures/lecture-%%NN%%-%%SLUG%%.qmd、slides/lecture-%%NN%%-%%SLUG%%.qmd、assets/figures/%%PREFIX%%-*.svg（新建 1 幅原创概念图）、assets/figures/CREDITS.md（只追加 1 行）。
- 不 git commit；不改 _data/、references.bib、_quarto.yml；不跑整站/book 渲染；不渲染其他讲次；**可执行代码块绝不写文件到 data/**（演示 write_csv/ggsave 等用 `#| eval: false # 原因: …`）。
- 不编造数字、文献、链接。所有数字以实际 R 输出/真实数据为准（一次 Rscript 验证）。
- 完成前不向用户提问；做完报告即可。

【读这些，读完即止（不要通读 glossary/schedule）】
1. docs/design/content-rebuild.md（全文，权威规范：§2 讲义、§3 幻灯片、§2.5 文风、§2.9 SVG）
2. lectures/lecture-01-r-and-rstudio.qmd 与 slides/lecture-01-r-and-rstudio.qmd（已完成的金标准样例：学结构、五步 H4 写法、practice-box、行内 R 验收、末尾导航栏；不要抄其内容；样例里的 l01 前缀换成你的 %%PREFIX%%）
3. 自己的旧稿 lectures/lecture-%%NN%%-%%SLUG%%.qmd 与 slides/lecture-%%NN%%-%%SLUG%%.qmd（frontmatter 的 title/subtitle 与顶部 .session-meta 栏、底部导航栏原样保留；旧稿文字与结构全部按规范重写）
4. `grep` _data/schedule.yml 与 docs/design/alignment-matrix.md 的 S%%NN%% 行；`grep` glossary.qmd 里本讲术语写法
5. 旧稿用到的 data/*.csv（先读列名与全部取值）；R/fonts.R

【S%%NN%% 元数据（frontmatter 必须与之逐字一致）】
session: %%SESSION%%, module: %%MODULE%%, syllabus_item: %%SYLLABUS_ITEM%%, time: {lecture: %%LECTURE%%, practice: %%PRACTICE%%, formal_lab: %%FORMAL%%}, deliverable: "%%DELIVERABLE%%", lo: [%%LO_LIST%%], keywords: [%%KEYWORDS%%]
学习目标（alignment-matrix 原文）：
%%LO_ITEMS%%
实践 %%PRACTICE%% 分钟（占 %%PCT%%%）→ 当堂任务 %%TASKS%% 个（含微实践、含交付物所需的完整任务）。

【讲义硬约束（scripts/validate_content.py 强制，细则见规范）】
- frontmatter 与 schedule.yml 一致；9 个必备二级标题依次为：本讲导读、学习目标、时间安排、核心概念、课堂实践、常见误区、小结、自测、延伸阅读。
- 本讲导读里保留 `source("R/fonts.R")` 的 include:false 代码块（照 S01 写法）+ 顶部 `::: {.session-meta}` 栏（照旧稿原文）+ 可选的读前须知 callout。
- `## 核心概念` 唯一；其下 3–5 个 `### 概念…`（`### 一幅图看数据` 不计入概念数）。恰好 2–3 个概念用五步 H4：`#### 情境：…` `#### 直觉：…` `#### 定义：…` `#### 示例：…` `#### 边界：…`；其余概念只用 `#### 定义：…` `#### 示例：…` `#### 边界：…`，且其文字不得出现「情境」「直觉」二字。不用 `::: {.concept-anchor}`。每个概念讲清「解决什么问题 / 为什么有效 / 何时失效」。
- 学习目标：编号列表 ≥3 条，格式 `1. **LO%%NN%%-1** 给定……能……`。
- 时间安排：两张表（环节时长表 + 文本等价说明），lecture %%LECTURE%% / practice %%PRACTICE%%，实践占 %%PCT%%%。
- 课堂实践：`::: {.practice-box}` 包裹；微实践 + 当堂任务；提示用 `<details><summary>提示（先独立尝试 5 分钟再展开）</summary>…</details>`；验收标准 checkbox 列表，数值用行内 R 实测（如 `r round(mean(...), 1)`）；自检清单；当堂交付物（%%DELIVERABLE%%）；提交说明（链接 ../assessment.qmd）。
- 常见误区 ≥3 条编号（误区 → 为什么错（依据：…）→ 正确理解 → 诊断题）；小结 ≤5 条完整句；自测 3–5 题编号 + `<details><summary>自测答案（先独立尝试 5 分钟再展开）</summary>…</details>`；延伸阅读 4–6 条，每条带「必读/选读/中文替代」+ 预计耗时；`@key` 只能是 references.bib 里存在的（先 grep；可用 wickham2023r4ds、dtu22100r4bds、bookbioinfo2026 等）。
- 代码：R ≥4.5，原生管道 `|>`，`<-`，不写 T/F；数据路径从 `data/` 起；library() 仅限 DESCRIPTION 里的包；随机设 set.seed()；单块 <15 秒；`#| eval: false # 原因: …` 必须在同一行带「# 原因」。禁止 setwd()/绝对路径。
- 行内 R 不要直接输出科学计数法（`signif(4.2e-06, 2)` 会被 Quarto 渲染成 `4.2^{-6}` 乱码）：用 `sprintf("%.1f × 10⁻⁶", p * 1e6)` 这类字符串写法。
- 图：动态图 `#| label: fig-%%PREFIX%%-<name>` + `#| fig-alt: …`；静态 SVG `![…](../assets/figures/%%PREFIX%%-<name>.svg){#fig-%%PREFIX%%-<name> width=92%}`，正文用 `@fig-%%PREFIX%%-<name>` 引用。`### 一幅图看数据` 放 1 幅 ggplot2 数据图。
- 原创概念图 SVG 1 幅放 assets/figures/%%PREFIX%%-<name>.svg：960×560 viewBox，背景 #f6f5f1，色板 #8a1c2b/#1f6f6b/#b7791f/#4a5899/#22272b/#f6f5f1，文字 ≥14px，不靠颜色单一编码，每个文本元素直接写 font-family 属性（不用 CSS <style>），含 <title>/<desc>，中文字体栈 "PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, Noto Sans SC, sans-serif"，等宽 "Menlo, Consolas, DejaVu Sans Mono, monospace"。用 python3 heredoc 一次生成，`python3 -c "import xml.dom.minidom as m; m.parse('…')"` 验 XML，自查坐标不重叠。CREDITS.md 追加一行（照 S01 那行格式：`| \\`%%PREFIX%%-<name>.svg\\` | S%%NN%% 概念X | …（原创） |`）。
- 字数：非代码中文 5,000–7,500 字（规范 §5 有计数脚本）；非 setup 代码块 5–8 个。
- 文风：自然中文、具体数据说话、短句长短交错，每段一个观点；禁用：不是……而是、首先/其次/最后、极大地/非常/旨在/至关重要/值得注意的是/不难发现/众所周知/显而易见/换句话说/也就是说/总的来说、加粗短句开头模板、破折号堆砌。

【幻灯片（另一体裁：课堂讲授稿，不是讲义复读）】
- slides/lecture-%%NN%%-%%SLUG%%.qmd：frontmatter title「第 %%NN%% 讲 · %%TITLE%%」、subtitle「R语言数据分析 · 中南大学生物医学信息系」、session: %%SESSION%%。
- 结构：封面（自动）+ `## 今天要带走的三件事` + `# 开场` + 每概念一个 `# 概念 N · …` 节（2–4 张 `##`，含 `## 当堂检测：…` 页）+ `# 课堂实践` + `## 任务卡…` + `## 验收标准与提示` + `## 五句话带走` + `## 下一讲预告`（%%NEXT_LINE%%）。
- 总页数（含封面与所有 `#` 节标题页）15–28，目标 ~25–27。
- 每个 `##` 内容页必须有 `::: notes`（2–4 句：讲什么、提问什么、易错点，含至少一个问句）；`#` 节标题页也写一句 notes。
- 每页 1 个核心观点；bullet ≤5 条；代码 ≤12 行；代码注释英文；不用 `###`；**不用 `$…$` 数学**（pptx 里会产生无 fallback 的 AlternateContent，LibreOffice/WPS 整页空白）；表格 ≤4 行且同页 bullet ≤2 条（内容超出会触发 Quarto 自动拆页，拆出的页没有 notes）。
- 至少 2 张「当堂检测」quiz 页（题在页面，答案在 notes）。

【验证（最后用 1 次 Bash 跑完）】
python3 scripts/validate_content.py
python3 scripts/check_deps.py
quarto render lectures/lecture-%%NN%%-%%SLUG%%.qmd
quarto render slides/lecture-%%NN%%-%%SLUG%%.qmd
python3 - <<'PY'
from pptx import Presentation
d = Presentation("_site/slides/lecture-%%NN%%-%%SLUG%%.pptx")
print("slides:", len(d.slides))
for i, s in enumerate(d.slides, 1):
    if s.slide_layout.name in ("Title Slide", "Section Header"):
        continue
    txt = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    assert txt.strip(), f"slide {i} missing notes"
print("notes OK")
PY
出错就修到通过；页数 < 预期说明有页被拆，精简后重渲染。

【完成报告】≤150 字：改了哪些文件、幻灯片页数、checks 结果、SVG 文件名。"""


def fill(template: str, sessions: list[dict], los: dict[str, list[str]], idx: int) -> str:
    s = sessions[idx]
    nn = f"{s['session']:02d}"
    practice = s["time"]["practice"]
    lecture = s["time"]["lecture"]
    formal = s["time"]["formal_lab"]
    pct = round(practice / 90 * 100)
    task_cap = 2 if practice <= 30 else 3
    nxt = sessions[idx + 1] if idx + 1 < len(sessions) else None
    if nxt is None:
        next_line = "本讲是最后一讲，预告改为「期末与回顾」"
    else:
        kind = "上机" if nxt["time"]["formal_lab"] > 0 else "实践"
        next_line = (
            f"第 {nxt['session']:02d} 讲 · {nxt['title']}"
            f"（{nxt['time']['lecture']}′ 讲授 + {nxt['time']['practice']}′ {kind}）"
        )
    lo_items = "\n".join(f"- {item}" for item in los.get(f"S{nn}", [])) or "- （alignment-matrix 未找到，请补读该行）"
    values = {
        "%%NN%%": nn,
        "%%SLUG%%": s["slug"],
        "%%TITLE%%": s["title"],
        "%%SESSION%%": str(s["session"]),
        "%%MODULE%%": str(s["module"]),
        "%%SYLLABUS_ITEM%%": str(s["syllabus_item"]),
        "%%LECTURE%%": str(lecture),
        "%%PRACTICE%%": str(practice),
        "%%FORMAL%%": str(formal),
        "%%PCT%%": str(pct),
        "%%TASKS%%": f"≤{task_cap}",
        "%%DELIVERABLE%%": s["deliverable"],
        "%%LO_LIST%%": ", ".join(s["lo"]),
        "%%KEYWORDS%%": ", ".join(s["keywords"]),
        "%%LO_ITEMS%%": lo_items,
        "%%NEXT_LINE%%": next_line,
        "%%PREFIX%%": f"l{nn}",
    }
    out = template
    for token, val in values.items():
        out = out.replace(token, val)
    return out


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    sessions = load_sessions()
    los = load_los()
    by_num = {f"{s['session']:02d}": i for i, s in enumerate(sessions)}
    for arg in args:
        key = arg.zfill(2)
        if key not in by_num:
            print(f"unknown session: {arg}", file=sys.stderr)
            return 1
        brief = fill(TEMPLATE, sessions, los, by_num[key])
        if "%%" in brief:
            print(f"warning: unreplaced token in S{key} brief", file=sys.stderr)
        print(f"========== S{key} ==========")
        print(brief)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
