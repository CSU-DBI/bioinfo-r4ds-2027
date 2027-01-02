# 《R语言数据分析》课程仓库（2027）

**中南大学 · 生物医学信息系**｜课程编号 280520Z10｜4.0 学分 · 64 学时（48 讲课 + 16 实践）

| | |
|---|---|
| 课程网站 | <https://csu-dbi.github.io/bioinfo-r4ds-2027/>（GitHub Actions 自动构建部署） |
| 课程内容 | 32 次课 × 2 学时（90 分钟）讲义 + 32 份自动生成 PPTX + 可下载书籍版（HTML/PDF/EPUB） |
| 授课对象 | 生物信息学专业（大二为主）、生物医药类智慧创新班 |
| 课程负责人 | 王诗翔 |

## 当前状态：32 讲全部交付（2027-01-02，大纲 v3）

教学大纲 v3（第 20 项改为「单细胞与空间组学」，融入 R/R Markdown、转录组与基因组突变内容，A2 改为提交后教师评分、不安排课堂汇报）已落到全部 32 讲讲义、课件、网站与书籍；两次大作业、变体库（A1 36 个 + A2 18 个）、模板、指南、20 道考核样题与 AI 政策全部上线。2027-01-02 完成独立评审、考核折算细则与全量验证，记录见 [`docs/design/evaluation-report.md`](docs/design/evaluation-report.md)。

- [`AGENTS.md`](AGENTS.md) — AI 与人类协作者的协作契约（课程事实、教学不变量、站点架构、质量门）
- [`docs/design/curriculum-map.md`](docs/design/curriculum-map.md) — 20 条大纲内容 ↔ 32 讲地图、时间账本
- [`docs/design/alignment-matrix.md`](docs/design/alignment-matrix.md) — 掌握/理解/了解层级、32 讲学习目标、期末蓝图
- [`docs/design/evaluation-report.md`](docs/design/evaluation-report.md) — 评审、处置与决策记录（含逐讲审计）

## 快速开始

```bash
make preview        # 本地预览网站（quarto preview）
make render         # 全量构建：网站 + 32 份 PPTX + 书籍（HTML/PDF/EPUB）归档
make check          # 全部 QA：导航同步 + 课程一致性 + 内容契约 + 全量构建 + 产物校验
make check-a11y     # 可访问性门（Playwright + axe-core；先 npm ci 并按 scripts/requirements-a11y.txt 安装）
make book           # 仅渲染书籍（book/_book）
make nav            # 从 _data/schedule.yml 重新生成讲义侧栏
```

首次使用需 R 4.5.2（课程锁定版本，配套 Bioconductor 3.22；依赖见 `DESCRIPTION`）、Quarto 1.11（CI 使用 1.11.10）、Python 3.13（`scripts/requirements.txt`）；本地跑可访问性门另需 Node.js 22（`npm ci`）与 `scripts/requirements-a11y.txt`。学生装环境的步骤见[第 0 讲 · 环境验收](https://csu-dbi.github.io/bioinfo-r4ds-2027/guides/setup)。

## 自动化管线

单一事实源自动派生全部产物：`_data/schedule.yml` → 讲义侧栏（`scripts/gen_nav.py`）与课程地图；讲义 qmd → 网站 HTML + PPTX（post-render 脚本注入页脚并打包）；讲义 qmd → 书籍项目（`book/`，HTML + PDF + EPUB）→ 归档到 `_site/downloads/`。CI（`.github/workflows/ci.yml`）在 push 与 PR 时跑同一链路：qa-static（导航同步 + 一致性 + 内容契约）→ render（`make render`）→ link-check（lychee 站内）→ a11y（Playwright + axe-core，亮/暗主题）→ deploy（GitHub Pages）。第三方 action 以完整 commit SHA 锁定，`.github/dependabot.yml` 每周自动升级。

## 参考材料

- *R for Data Science* (2e)：<https://r4ds.hadley.nz/>（仅借鉴概念与章节组织，不改写原书）
- *Data Analysis for the Life Sciences*（PH525x）：<https://genomicsclass.github.io/book/>（许可待核实）
- *Modern Statistics for Modern Biology*：<https://www.huber.embl.de/msmb/>（许可待核实）
- *The RBioc Book*：<https://seandavi.github.io/RBiocBook>（CC BY 4.0）
- *R for Bio Data Science*（DTU）：<https://r4bds.github.io/>（仅借鉴结构）
- Quarto：<https://quarto.org/>｜Bioconductor：<https://bioconductor.org/>

## 许可

- 课程内容（讲义、幻灯片、网站文字与图、书籍）：CC BY-NC-SA 4.0
- 代码（R、Python、脚本、模板）：MIT License

分层许可全文见 [`license.qmd`](license.qmd)；第三方素材出处见 `assets/figures/CREDITS.md` 与 `data/README.md`。
