# 《R语言数据分析》课程仓库总体规划（Repository Plan）

> **版本**：v0.7（2027-01-02）｜**2027-01-01 v3 调整**：教学大纲第 20 项改为「单细胞与空间组学」，R/R Markdown、转录组数据分析、基因组突变分析融入既有条目；大作业 2 改为提交后教师评分（不安排课堂汇报与答辩）；本文件涉及 S31/S32、A2 时间线与核验方式的表述已同步。**2027-01-02 独立评审轮**：同步可访问性门（`scripts/check_a11y.py` + CI `a11y` job）、`validate_content.py` 书籍陈旧措辞检查、实际 QA 能力与依赖事实，闭合评审 A/B/C 报告全部 High/Medium（详见 `evaluation-report.md` §13–§14）；考核折算、20 道样题、缓考与复核申诉、抽检规则与 A2 个人维度计分同步写入 `assessment.qmd`
> **状态**：规划完成，负责人三轮反馈后**全部决策关闭**（`evaluation-report.md` §7/§9）
> **配套文件**：`AGENTS.md`（协作契约）、`docs/design/curriculum-map.md`（32 讲地图）、`docs/design/alignment-matrix.md`（层级与学习目标矩阵）、`docs/design/evaluation-report.md`（多角色评审与修订记录）

---

## 1. 目标与约束

为中南大学生物信息学专业（大二为主）与生物医药类智慧创新班建设《R语言数据分析》（280520Z10）课程的**一站式教学仓库与课程网站**：

1. **基于 Quarto 搭建全部课程内容与网站**，自包含、可部署（GitHub Pages）。
2. **与官方教学大纲完全匹配**：20 条教学内容、64 学时（48 讲课含研讨 + 16 实践），拆成 **32 次课 × 2 学时（90 分钟）**。讲义达到**可打磨出版图书**的详细度，以**解构概念与原理**为核心，**示例/实例驱动**。
3. **每节课 30%–50% 时间动手实践，当堂完成作业**（应对学生用 AI 代做课后作业导致学习失效的问题）。
4. **全自动生成每次课的 PPTX**，统一设计风格，教师可在 PowerPoint 中微调。
5. 学生可在网站完成**了解 → 学习 → 练习**全流程，内容逐层深入统计、分析、可视化与基因组学。
6. **两次差异化大作业**（期中一次、期末一次），每位学生可按情况选择/变换方向与变体。
7. 有效利用 **GitHub Actions** 做检查、构建、校验与部署。
8. 全新设计与布局（含课程首页），**不照搬** `WangLabCSU/courses` 的结构与页面。

---

## 2. 调研综述

### 2.1 已调研输入

| 输入 | 关键收获 | 如何在设计中利用 |
|---|---|---|
| **官方教学大纲**（`280520Z10《R语言数据分析》教学大纲-20270101-v3`（在 2026-12-22 v2 基础上修订）） | 课程说明、达成目标（知识/能力/素质）、20 条教学内容及学时/重点难点/教学方案设计/思政元素、7 项实践教学内容、考核方式（40/20/10/30）、大纲主撰人与审核人 | 作为**唯一内容边界与事实源**：抽取为 `_data/syllabus.yml` 与 `syllabus.qmd` 逐字转写；32 讲逐条映射 |
| **R for Data Science (2e)**（r4ds.hadley.nz） | tidyverse 工作流（导入→整理→转换→可视化→编程→沟通）、Quarto、函数/迭代、base R 野外指南；「整场比赛（Whole game）」先见森林后见树木的写法 | M1、M3 的章节骨架与写作风格；**仅借鉴概念与章节组织，不翻译、不复制、不改写/改编原书正文与示例**（CC BY-NC-ND）；示例独立编写为生物医学情境并引用章节 |
| **Data Analysis for the Life Sciences / PH525x**（genomicsclass.github.io/book） | 面向生命科学的统计推断、高维推断、线性模型、批次效应、降维/聚类、机器学习；真实生信数据集（如 GSE5859Subset） | M2–M5 的统计叙事与案例；数据集登记后本地化 |
| **Modern Statistics for Modern Biology**（huber.embl.de/msmb） | 距离、聚类、PCA/SVD、高维数据、模拟、稳健统计等「现代统计」视角；概念先行 | M2–M3 的统计深度与「概念解构」范式 |
| **The RBioc Book**（seandavi.github.io/RBiocBook，CC BY 4.0） | Bioconductor 对象（SummarizedExperiment、GRanges、TxDb、GEOquery）；以「图式（schema）」组织学习；Quarto book 工程实践（`freeze: auto`、llms.txt、可访问写作）；机器学习/单细胞章节 | M4 的对象与流程；Quarto 工程技术（freeze、目录组织、贡献者/许可/引用规范） |
| **R for Bio Data Science**（r4bds.github.io，DTU 22100/22160，CC BY-NC-ND 4.0） | 课程元素分层（Lab / Primer / Guide）、每周小组作业与反馈、项目里程碑、**AI 使用声明（Declaration of AI Use）**、协作与可重复性的课程文化 | 课程元素命名与学习路径；大作业 AI 声明与项目里程碑；**只借鉴结构** |
| **`WangLabCSU/courses`**（参考仓库） | 院系标识与教师信息规范、Quarto 网站 + GitHub Pages 部署经验、多子项目结构的链接陷阱（根目录/子目录 `.qmd` vs `.html` 混用） | 借鉴院系品牌信息规范；校徽、教师照片使用前须取得授权且不纳入 CC 许可；**放弃多子项目结构**，改用单项目网站（详见 §5.1） |
| **2026 年旧版备课材料**（Kimi 材料、v2–v5 课件；本地归档） | 32 次课选题顺序与「三书融合」思路、旧版讲义/幻灯片/作业草稿、旧版多角色评审的教训（首讲过载、管道不统一、部分题目歧义、数据下载依赖网络） | 仅作内部参考：沿用经过验证的素材与案例，**重新撰写并修正**旧版问题；不直接照搬 |
| **Quarto 官方文档与本地实验** | `format: pptx` 配合 `reference-doc` 自动生成 PPTX；**Quarto 网站项目会渲染 `.pptx` 页面并复制到 `_site/slides/`**（本地 1.9.36 已验证）；条件内容（`when-format`）；GitHub Pages 部署；Quarto 搜索 | 单项目「网站 + PPTX 一站式构建」；CI 设计 |

### 2.2 旧版经验教训（直接转化为规范）

- 第 1 课内容过载 → 旧版把环境安装、Quarto、Git 全部堆进首讲；2027-01-01 调整为首讲只保留「R 工作台 + 向量 + Quarto/Git 最小闭环」，环境安装要点并入 S01 导读与 `guides/setup.qmd` 第 0 讲，完整报告结构与包管理留给 S02 与 `guides/`。
- 管道混用 `|>` / `%>%` → 全课程统一 `|>`（R ≥ 4.5）。
- 题库/题面歧义、依赖在线下载 → 数据本地化 + `data/README.md` 登记；标题/答案须经评审代理核查。
- 旧版幻灯片（pptd/pptx）设计与本轮目标不一致 → 重新设计统一 `reference.pptx` 与课件结构。
- 旧版「科学家故事」作为固定栏目 → 不强制每讲人物故事；仅在能自然引出概念时以短注出现（避免贴标签式「思政」）。

### 2.3 设计立场

- **内容**：大纲为骨、五书为血肉、生物医学案例为皮肤；所有文字原创，引用规范；大纲「掌握/理解/了解」分层落实为 `syllabus.yml` 的 `level` 与 `docs/design/alignment-matrix.md`。
- **教学**：概念解构五步（情境→直觉→定义→示例→边界）+ 每讲 2–3 个核心概念走完整五步 + 每讲 30%–50% 动手实践 + 当堂交付。
- **技术**：单一 Quarto 项目、单一事实源（`_data/schedule.yml` → 导航/页面/时间条）、自动化质量门（脚本 + CI）、PPTX 由源文件自动生成。
- **体验**：新首页与视觉系统「实验记录本 × 数据图谱」；学生从首页 3 次点击内可到任意一讲的讲义/实践/PPT；首页含「三步开始」与本周截止动态卡。

---

## 3. 课程设计

### 3.1 结构

五大模块、32 讲，完整映射见 `docs/design/curriculum-map.md`：

| 模块 | 讲次 | 大纲条目 | 主题 |
|---|---|---|---|
| M1 数据科学工作流：从 R 到可重复报告 | S01–S04 | 1–2 | RStudio/Positron、Quarto 与 Git、数据结构、数据导入与 dplyr、tidyr、ggplot2 |
| M2 从不确定性到证据：概率、推断与模拟 | S05–S11 | 3–7 | EDA 与稳健统计、概率分布、CLT/过度离散、估计与假设检验、t/非参数检验、多重检验、功效与蒙特卡洛 |
| M3 建模与探索：线性模型与多元统计 | S12–S18 | 8–11 | 矩阵代数、线性模型（3 讲）、距离、PCA、聚类 |
| M4 基因组学数据科学：Bioconductor 与高通量模型 | S19–S28 | 12–18 | SE、实验设计/混杂/标准化、批次、经验贝叶斯、高通量模型（3 讲：模型→limma-voom→DESeq2/edgeR）、GRanges、富集、生存 |
| M5 机器学习与单细胞组学 | S29–S32 | 19–20 | 机器学习（2 讲）、单细胞转录组（1 讲）、空间转录组工作坊（1 讲） |

### 3.2 90 分钟课堂节奏（模板）

| 时段 | 内容 | 30′ 实践课 | 45′ 实践课 |
|---|---|---:|---:|
| 开场 | 本讲导读、真实问题、与上一讲连接 | 5′ | 5′ |
| 概念 1–2 | 情境→直觉→定义→示例→边界，穿插提问 | 25′ | 20′ |
| 随堂微练 | 2–5 分钟小练（口头/一行代码/投票）——计入实践 | 5′ | 5′ |
| 概念 3–4 | 进阶概念、案例、误区 | 25′ | 15′ |
| 当堂实践 | 任务卡 → 独立/结对完成 → 提交当堂交付物——计入实践 | 25′ | 40′ |
| 小结 | 要点回顾、布置预习 | 5′ | 5′ |
| **合计** | 讲授 = 开场+概念+小结；实践 = 微练+当堂实践 | **90′（60+30）** | **90′（45+45）** |

> 每讲的 `lectureMin/practiceMin` 由 `schedule.yml` 固定，页面顶部「时间安排」组件据此渲染 90 分钟条带图（含文本等价物）；上表是通用模板，具体讲次可调整内部顺序但必须满足 `lecture+practice=90`。**口径**：随堂微练计入 `practiceMin`，「动手分钟 = 学生活动分钟」，不设第二本账；`validate_curriculum.py` 允许 27–45 分钟任意整数（本项目取 30 或 45）。S32 为唯一例外（90′ 空间转录组工作坊，整节按项目实践计）。

### 3.3 讲义质量要求（可出版级的门槛）

- 每讲正文 ≥3,000 中文字（不含代码与答案），每个核心概念 ≥400 字；完整句子、逻辑衔接、可脱离课堂阅读。
- 每讲 **2–3 个核心概念**完成完整「概念解构五步」（五个可见锚点：情境/直觉/定义/示例/边界；QA 检查锚点标签），其余知晓级概念用「定义–示例–边界」简写；**核心概念总数 3–5 个**。
- 每讲 ≥3 条「常见误区」（注明来源：文献/往年错误/前测，并配 1 道诊断题）、3–5 条可测量学习目标（来自 `docs/design/alignment-matrix.md`，动词与层级匹配）、≥1 个科研诚信/统计伦理提示（自然融入）。
- 每讲「课堂实践」：30′ 课恰为 1 个当堂任务（可另加 ≤5′ 微实践）、45′ 课 ≤3 个任务，任务内子步骤写作「第 N 步」不计为独立任务；含 1 个迁移任务 + 1 分钟出口卡；公开页给任务目标、提示、验收标准、自检清单、常见错误、当堂交付物、提交方式；**完整答案分层**：示例/自测用 `<details>` 折叠（先提示「先独立尝试 5 分钟再展开」），当堂交付任务的答案由课程组在私有教学空间维护，不放进公开仓库（见 evaluation-report §11.2）；实践任务与示例同构但不同数据。
- 代码块可运行、可复现（`set.seed`）、数据本地化（输入来自 `data/` 或包内数据，不依赖其他讲次内存对象）；图表带替代文本（`#| fig-alt` 写清对象 + 结论）与 `#| label: fig-lXX-…`。
- 内容来源与引用齐全；无 `TODO`/占位；`eval: false` 写成 `#| eval: false # 原因: …`。

### 3.4 幻灯片（PPTX）自动生成与设计系统

**管线**：公共选项放 `slides/_metadata.yml`（`reference-doc: ../assets/slides/reference.pptx`、`slide-level: 2`、`fig-dpi: 200`、图尺寸约 8×4.5）；`slides/lecture-XX-<slug>.qmd` 声明 `format: pptx` → `quarto render` → `_site/slides/lecture-XX-<slug>.pptx`；讲义页顶部/底部提供下载按钮；`project: post-render: scripts/postrender.py` 读取 `QUARTO_PROJECT_OUTPUT_FILES`，统一注入页码/页脚、检查图片 `descr`/notes 覆盖/TODO、打包 PPTX zip（在 `quarto render` 之后运行，先于 validate/upload）。

**统一设计系统（`reference.pptx` + 规范）**：

- 画布 16:9；色板：墨色 `#1E1E1C`、纸色 `#FAF8F4`、中南红（主色，克制使用）、琥珀（强调/数据高亮）、青绿（实践/行动）。深色适配不做（PPTX 投影以浅色纸感为主）。
- 字体：中文主题 `a:ea` 设为「Microsoft YaHei（微软雅黑）」、西文 `Segoe UI`/`Calibri`、代码 `Consolas`（注意：Pandoc 默认模板 `a:ea` 为空、Hans 会回退宋体，必须在主题 XML 中显式设置；YaHei 在 macOS/Linux 缺失，LibreOffice 抽检用 fontconfig 别名到 Noto Sans CJK）。字号：标题 ≥ 32pt，**正文 ≥ 24pt，代码 ≥ 16pt**；幻灯片代码注释用英文（避免中文字体回退导致换行）。
- 模板作为**受控设计资产**：PowerPoint 精修 + 可重跑的小型 XML 补丁脚本（`scripts/patch_reference_pptx.py`，因 python-pptx 无公开 API 修改 `theme1.xml`/`p:txStyles`，只能改 raw XML）；保留 Pandoc 的 11 个标准版式名并逐一用 sample deck 验证（没有「结束页」版式，改名会回退默认）；页脚/页码由 `postrender.py` 逐页注入文本框（比依赖母版字段跨查看器更稳）。
- 课件结构：封面（Title Slide）→ 本讲地图/学习目标 → 3–5 个 `#` 分节（Section Header）→ 内容页（1 页 1 观点，≤5 条要点，代码 ≤12 行）→ **课堂实践页（任务 + 时间 + 当堂交付物）** → 小结 → 下一讲预告。
- **每张内容页必须有讲稿备注**（`::: notes`，2–4 句：讲什么、提问什么、学生易错点）；内容页备注覆盖率 **100%**（除 Title Slide / Section Header，按 `slide_layout.name` 判定）。
- **可微调**：教师下载 `.pptx` 后在 PowerPoint 中直接改（临时课堂版本不入库）；需要长期修改时改 `slides/*.qmd` 源并重新生成。
- 校验：每份 15–28 页、封面+分节+实践+小结页齐全、无 `TODO/TBD`（含 notes）、pptx 合法 zip 且 python-pptx 可打开、图片有 `descr` 替代文本。
- 模板生成用 Quarto 自带 Pandoc：`quarto --paths` 推得 `bin/tools/<arch>/pandoc`，不要用系统 Pandoc（版本不同）。

### 3.5 两次差异化大作业设计

**共同框架**（详见 `assignments/`，实施阶段编写）：

- **完成方式**：大作业 1 个人完成；大作业 2 按大纲「分组完成」采用 2–3 人小组 + 组内**个人贡献声明**（每人提交书面代码解释）。两项均交：**主件为纸质报告**（Quarto 渲染打印件，AI 使用声明附于报告附录之前（模板第 6 节））+ **电子附件经课程邮箱提交**（`.qmd` 源码、可运行代码、数据来源说明、书面代码解释；邮箱地址与命名规范开班前公布）+ 数据/变体编号；教师对 20%–30% 的电子附件实际运行核验可重复性。
- **代码解释与核验**：全员提交**书面代码解释**（关键代码段逐行/逐块说明，模板见 `assignments/templates/`）；A1 在 S19 开场 15′ 抽签问答（5 人 × 3′，含 2 个追问）；A2 改为提交后由教师按 rubric 评分，不安排课堂汇报与答辩，教师随机抽查 20%–30% 电子附件重跑核验并对照书面代码解释；首次解释不清者给一次补充机会。
- **变体机制**：`assignments/variants/variants-a1.csv` 与 `variants-a2.csv` 维护变体库，`scripts/check_variants.py` 自动核验数量、分轨、数据列、扰动有效性与候选文献映射（人工抽查补充）。每个变体包含：编号、方向（Track）、数据集与切片规则、研究问题、必需方法、**该变体的扰动参数（缺失、异常值、混杂中的一项或多项，见变体库）**、交付清单、验收标准、**中间检查点**（样本量、缺失数、组均值、top5 logFC 等，不提供单一标准答案；完整核对表在教师私有教学空间维护）。**变体数 ≥ 班额 × 1.3**（2027 春按约 24 人：A1 个人 36 个；A2 按组分派，组级变体 18 个 ≥ 12 组 × 1.3，Tracks A–D 各 4 个、Track E 2 个）。
- **「根据情况变换」的规则**：学号映射默认唯一变体（公开登记表防撞题）+ 自选 + 系统分配兜底；**计划提交前（A1 为 S15，A2 为 S29）可无条件更换 1 次**（两项各 1 次，登记不扣分）；设备、健康、交换、竞赛等特殊情况可申请延期或替代交付（远程提交/书面补充），不扣分。
- **共同核心 + 可选进阶挑战**：题目分共同核心任务与可选进阶挑战（加分项/挑战徽章）；**同一份 100 分 rubric 评所有提交，不按难度封顶**；各 Track 在「深度」维度使用各自描述语，两端均可满分。开学用每 Track 1 份样例由 2 位教师校准评分。
- **防代做**：数据切片参数化 + 变体编号校验 + 全员书面代码解释 + 教师抽查重跑 + 过程证据（平台提交历史或 3 次草稿，或 S02 15′ Git 入门）+ AI 使用声明。

**大作业 1（期中，权重 10%；个人）——「综合数据分析报告：从数据到模型」**

| Track | 主题 | 数据/任务 | 核心方法 |
|---|---|---|---|
| A | 临床/表型数据分析 | 课程提供的去标识表型数据（含缺失与异常） | EDA、描述统计、t/Wilcoxon、线性回归与诊断 |
| B | 基因表达与表型关联 | 表达矩阵切片 + 临床变量 | 标准化、相关、简单/多元线性回归、交互 |
| C | 模拟研究：方法比较 | 指定模拟场景（如偏态/异方差/离群） | 蒙特卡洛、t 检验 vs Wilcoxon、回归违背假设 |
| D | 文献复现 | 开放论文/数据集的表格或图复现（**须用 R 复现至少 1 张图/表**） | 数据整理、统计复现、差异说明 |

提交节点：**S13 公布 → S15 交 1 页计划（问题、数据、方法）→ S18 课堂交纸质报告（当天交电子附件）；S19 开场 15′ 抽签问答（5 人 × 3′，计入讲授研讨）**。

**大作业 2（期末，权重 10%；2–3 人小组）——「从高通量数据到生物学发现」或「文献批判性分析」**

| Track | 主题 | 数据/任务 | 核心方法 |
|---|---|---|---|
| A | RNA-seq 差异表达完整项目 | airway 或课程数据（含批次/多因素） | SE、标准化、PCA 质控、limma-voom 或 DESeq2、多重检验、volcano/MA |
| B | 基因组区间与富集分析 | ChIP-seq peaks / 差异基因列表 | GRanges 注释、ORA/GSEA、可视化 |
| C | 生存分析与临床预后 | 临床 + 分子数据 | KM、log-rank、Cox、cutoff 偏倚讨论 |
| D | 文献解读与批判性分析 | 任选 1 篇 2015 年后使用组学/统计方法的研究 | 研究设计、统计方法、可重复性、图表解读、局限性批判（**须用 R 复现 1 张图并做 1 项再分析**） |
| E（延伸） | 机器学习组学分类 | 课程组学小样本数据 | 划分、CV、glmnet/随机森林、ROC-AUC、报告（延伸方向，计划于 S30 课后提交） |

提交节点：**S25 公布 Track A–D（Track E 为延伸）→ S29 选定方向并交计划（Track E 于 S30 课后交）→ S31 课后书面进度检查（数据/代码/1 张图 + 修改计划）→ 期末周截止终稿**；S30 为机器学习讲课，S31–S32 为单细胞与空间组学。大作业 2 提交后由教师按 rubric 评分，不安排课堂汇报与答辩。必做覆盖 S19–S28；S29–S30 与 Track E 为延伸。

**评分（总 100 分，统一 rubric）**：问题与设计 15｜数据与方法正确性 30｜结果解读与批判性 20｜可重复性与代码质量 15｜报告表达 10｜代码解释与核验 5｜AI 使用与诚信 5。所有 Track 同一 rubric、满分 100；进阶挑战为加分项/徽章（不另设 85 分上限）。

### 3.6 学术诚信与 AI 政策要点

**学生端三分法**（完整场景表、声明模板与申诉流程见根目录 `ai-policy.qmd`）：

| 场景 | 允许 | 须声明/证据 | 禁止与后果 |
|---|---|---|---|
| 课堂实践、当堂作业 | 仅 RStudio 或 Positron（关闭 `ai.enabled` 与 `assistant.enabled`）与课程网站（机房断网、手机入袋；自备电脑按机房规则） | 当堂提交，离开教室前完成 | 生成式 AI 代做：本次记 0，可要求当场口述代码 |
| 大作业 | 解释概念、查语法、解释报错、润色文字、写注释、生成测试用例 | AI 使用声明五字段（工具/版本/日期/提示摘要/核验方式）；**未使用也声明**；缺声明：「AI 使用与诚信」维度 0 分并另扣 10 分（最多损失 15 分） | 代写分析代码/结果/解读、编造引用或运行结果；以「能否解释每一行」为判据，不能解释的部分不计分 |
| 期末上机考试（40%） | 闭卷、断网；可用 R 自带帮助与离线包文档；**禁带任何电子产品与手写材料**（考试机除外）（已确认） | 考场规则公布于 `assessment.qmd` | 任何 AI 工具或联网：按学校学术诚信规定处理 |

- **判据**：书面代码解释 + 教师抽查重跑（20%–30%）；A1 为 S19 抽签问答，A2 不安排课堂汇报与答辩；「能否解释每一行」是核心判据。
- **违规处理**：先约谈 + 一次补充解释机会；仍不能解释按学校学术诚信规定处理；公布申诉渠道。
- `ai-policy.qmd` 提供 8–10 个场景表（允许/须声明/禁止）与声明模板；`guides/ai-learning.qmd` 提供「如何负责任地用 AI 学 R」。

### 3.7 考核与网站衔接

| 考核项 | 占比 | 网站载体 | 设计 |
|---|---|---|---|
| 期末考核 | 40% | `assessment.qmd` + 期末复习页 + `alignment-matrix.md` 蓝图 | 闭卷上机 120 分钟：A 概念辨析与输出预测 30%｜B 代码找错与修复 40%｜C 小分析 30%；20 道样题（覆盖全部 20 条大纲内容）供考前按 120 分钟闭卷自测；A/B 卷题库按蓝图覆盖；A/B/C 按 30/40/30 分采分，评分细则见 `assessment.qmd#评分细则`（阅卷前统一采分点并双人试评）；可用 R 自带帮助与离线文档（考试机），禁带电子产品与手写材料；缓考、缺考与考试机故障规则写入 `assessment.qmd` |
| 两次大作业 | 20% | `assignments/` | 见 §3.5；各 10%；统一 100 分 rubric；缺 AI 声明：「AI 使用与诚信」维度 0 分并另扣 10 分；主件纸质报告 + 电子附件经课程邮箱提交（书面代码解释，无录屏）；A2 前五维度按小组评分、后两维度按个人材料评分 |
| 课堂表现 | 10% | `assessment.qmd` | 课堂参与 5%（提问、小组讨论、案例分析与当堂有效发言）+ 当堂交付完成度 5%（0/0.5/1，全部必交）；24 人小班用记录表逐讲登记 |
| 平时作业 | 30% | 讲义当堂交付物 → `assessment.qmd` | 16 次 checkpoint（每 2 讲 1 次：S02、S04、…、S32，覆盖相邻两讲，抽 1 个验收点，去掉最低 2 次）20% + 2 次模块综合小任务（S11、S28 当堂交付物，各 5%）10%；当堂交付当堂结束前提交（纸质练习单或现场电子收集），截止时刻、补交规则、缓考与复核申诉写入 `assessment.qmd` |

- **补交与豁免**：因病、事假或设备故障可补交；每学期 2 次自助延后提交（无需理由）；规则在第一讲公布。
- **第 0 讲（不计分）**：开课前 48 小时提交 `sessionInfo()` + 六项自检；未通过者参加机房补修或云端备用。

---

## 4. 网站信息架构与视觉设计

### 4.1 页面清单

| 路径 | 页面 | 要点 |
|---|---|---|
| `index.qmd` | 课程首页 | 全新设计（§4.2） |
| `schedule.qmd` | 课程地图 | 由 `schedule.yml` 渲染的 32 讲总表，可按模块筛选，列：讲次、主题、大纲对应、时间条（讲授/实践）、当堂交付物、讲义/PPT/实践链接 |
| `syllabus.qmd` | 教学大纲 | 官方大纲逐字转写（含 20 条内容表、7 项实践、考核方式）+ 20↔32 映射表 + 学时核对 |
| `modules/module-01..05-*.qmd` | 模块导览 ×5 | 模块目标、对应大纲条目、讲次列表、学完能做什么 |
| `lectures/lecture-XX-*.qmd` | 讲义 ×32 | 详细讲义 + 课堂实践 + 当堂交付物 + 上/下一讲 + PPTX 下载 |
| `slides/lecture-XX-*.qmd` | 幻灯片源 ×32 | 渲染为 `.pptx`（不生成 HTML 页面） |
| `assignments/index.qmd`、`assignment-1.qmd`、`assignment-2.qmd`、`rubrics.qmd` | 大作业 | 要求、变体说明、时间线、rubric、模板、AI 声明格式 |
| `ai-policy.qmd`（根目录） | AI 使用与学术诚信政策 | 三分法场景表（8–10 例）、AI 使用声明模板（五字段）、违规处理与申诉流程 |
| `guides/`（`setup.qmd`、`quarto.qmd`、`git.qmd`、`submit.qmd`、`ai-learning.qmd`、`faq.qmd`） | 学习指南 | **第 0 讲 · 环境验收**（开课前 48h 六项自检、国内镜像、云端备用）、Quarto 与 Git 速查（S01 已给最小闭环，指南供复习与排错）、提交指南、AI 学习指南、FAQ |
| `resources.qmd` | 延伸资源 | 教材章节链接、论文、数据集、工具、课程 |
| `glossary.qmd` | 术语表 | 中英对照术语 + 一句话解释 + 主讲授讲次 |
| `about.qmd`、`license.qmd` | 关于与许可 | 教学团队、课程沿革、许可与引用方式 |

### 4.2 首页设计概念：「实验记录本 × 数据图谱」

**定位**：像一本精心排版的现代科学笔记，而不是模板化课程门户。避免「红色渐变大 banner + 卡片堆叠」的旧版样式。

**视觉系统（拟）**：

- 背景：暖纸色 `#FAF8F2`，正文墨色 `#1E1E1C`；主色中南红（`#8A1C2B` 量级）只用于关键强调与链接；实践/行动色青绿；数据高亮琥珀；细网格/刻度线作为「记录本」装饰元素（CSS 背景，不抢内容）。
- 字体：拉丁/希腊/数学符号自托管子集（Source Sans 3 正文、Source Serif 4 标题、JetBrains Mono 代码，SIL OFL 1.1，`assets/fonts/` 与 `styles/fonts.css`），汉字回退系统 CJK 字体栈（Noto SC → 苹方 → 微软雅黑 / 宋体）；网站、HTML 书、Typst PDF 与 EPUB 共用同一套栈与令牌（见 `assets/fonts/README.md`）。
- 组件：章节编号（如 `01 / 32`）、时间条（90′ 中 30–45′ 实践高亮，须有文本等价物）、模块色带、标签 chips、callout 五类样式（概念/提示/误区/科研诚信/重点）、「当堂交付」印章式徽标、面包屑、上一讲/下一讲大按钮（语义化 `<a>`，可键盘操作）。
- 可访问性：信息编码不只靠颜色（同时用形状/线型/文字）；每张内容图有「对象 + 结论」alt（装饰图 `alt=\"\"`）；标题层级不跳级；链接文字可独立表意；深色模式对比度 WCAG AA；尊重 `prefers-reduced-motion`。
- 深色模式：`course-dark.scss` 配套。

**首页区块（自上而下）**：

1. **Hero**：眉毛行「中南大学 · 生物医学信息系 · 课程编号 280520Z10」；大标题「R语言数据分析」+ 英文副标题 + 一句话定位（学生收益表述）；meta chips（64 学时 · 32 讲 · 16 学时上机 · 2 次大作业）；**主按钮「三步开始」**：① 装环境（第 0 讲）→ ② 看本周 20′ 预习卡（1 问题 + 1 预测）→ ③ 带问题来课堂；次级 CTA「还没装 R？先看安装指南」「查看课程地图」；「下载全部 PPT」降为 footer 次级入口；右侧/背景为抽象「数据图谱」SVG（散点×基因坐标×笔记本格线）。
2. **本周/下次截止动态卡**：当前讲次、下次 checkpoint 与当堂交付物、下次大作业节点（数据来自 `schedule.yml` 渲染）。
3. **这门课怎么学**：四张主张卡（解构概念与原理 / 生物医学实例驱动 / 每堂 30%–50% 动手 / 当堂完成并提交）+ **学习预算**（课前 20′、课中 90′、课后 ≤2 h；大作业周 6–8 h）。
4. **90 分钟的一堂课**：横向时间轴（导读 → 概念 → 当堂实践 [高亮] → 小结），文本等价物同步给出。
5. **五段学习旅程**：M1–M5 模块路径（每模块：讲次范围、大纲条目、3 个能力点、模块链接），像地图路线一样串联。
6. **32 讲一览**：32 个讲次瓦片（编号、标题、模块色、实践占比小标记，颜色之外另有文字/形状标记），点击跳转讲义；支持按模块筛选（轻量 JS，键盘可操作）。
7. **你的作品路径**：「32 份当堂交付 → 1 份期中报告 → 1 份期末项目」；往届优秀样例（经书面同意并去标识）。
8. **两次大作业**：两张卡（期中个人 / 期末小组：时间线、方向、交付物、评分要点，避免 rubric/Track 术语）→ 链接到 `assignments/`。
9. **教学团队 & 资源入口**：教师卡片（照片、邮箱、实验室）；环境安装、Quarto 指南、术语表、FAQ、GitHub 仓库入口。
10. **Footer**：许可（分层）、更新时间、CC BY-NC-SA + MIT、GitHub。

> 首页与讲义页的视觉实现将在 Phase 1 通过 `frontend-design` 技能打磨，先出 1 个高保真首页 + 1 个讲义样板页经负责人确认，再批量套用。

### 4.3 导航

- **顶部导航**：首页｜课程地图｜教学大纲｜讲义（下拉：5 个模块 + 「全部 32 讲」）｜大作业｜指南｜资源｜关于；右侧：搜索、GitHub、深色模式切换。导航项由脚本从 `schedule.yml` 生成并做 `--check` 比对。
- **讲义页左侧栏（docked，命名 `lectures-nav`）**：`lectures/_metadata.yml` 写 `sidebar: lectures-nav`，仅讲义页启用（实测全局 sidebar 会泄漏到首页等页面；`contents: auto` 会把 `slides/` 纳入侧栏，禁止使用）；模块分组列出 32 讲，当前讲高亮，顶部有「课程地图」；**PPTX 下载不挂 sidebar，放页内按钮**。
- **讲义页内**：右侧页内目录（toc）；顶部显示课程标签；底部「上一讲 / 下一讲」+「下载本讲 PPTX」+「回到课程地图」。
- **面包屑**：首页 / 模块 / 第 XX 讲。

### 4.4 页面模板细节（讲义页）

- 顶部信息条（`.session-meta`）：讲次徽章、所属模块、对应大纲条目、层级（掌握/理解/了解）、关键词 chips。
- 90 分钟时间条（`.time-budget`）：按 frontmatter `lecture/practice/formal_lab` 自动绘制分段条、图例与**文本等价物**（如「讲授 60′（概念 50′ + 小结 10′），实践 30′」）。
- 学习目标（`.objectives`，带 LO 编号）、概念区块（`.concept`，核心概念含情境/直觉/定义/示例/边界五锚点）、实践区块（`.practice-box`，含计时徽标、任务、提示、验收清单、自检清单、常见错误、折叠答案（仅示例/自测）、当堂交付）、误区表、小结卡片、自测、延伸阅读（每条带 必读/选读/中文替代 + 耗时）。
- 顶部/底部「下载 PPTX」按钮指向 `../slides/lecture-XX-<slug>.pptx`。
- 页面底部：上一讲 / 下一讲导航、所属模块链接、PPTX 下载（语义化 `<a>`，可键盘操作）。

---

## 5. 技术架构

### 5.1 Quarto：单项目网站（关键决策）

- **一个根 `_quarto.yml`**（`project.type: website`），`output-dir: _site`。不使用参考仓库的「根站点 + 子课程独立项目」结构——该结构导致 `.qmd` 与 `.html` 链接规则复杂、重复渲染等已知问题（见参考仓库 AGENTS.md §8 Q5–Q8）。
- 根目录 `quarto render` 一次构建：所有 HTML 页面 + 所有 PPTX 页面 + 搜索索引。
- `slides/*.qmd` 声明 `format: pptx`：本地 Quarto 1.9.36 实测网站项目会把它们渲染为 `_site/slides/*.pptx` 并在 HTML 中保留 `.pptx` 链接。
- 链接规则：站内页面用 `.qmd`；资源（pptx、数据）用相对路径；外链完整 URL。
- `execute: freeze: auto`：freeze 缓存为**本地开发加速**，不入库（2026-12-29 修订，见 AGENTS §4.3）。CI 全量执行源文件，产物经 artifact 部署——上线内容永远等于最新源，不存在冻结漂移；代价是 CI 渲染耗时增加（R 环境已缓存，执行约 10–15 分钟）。
- `project.execute-dir: project`（本地已实测；**必须放在 `project:` 下**，放顶层会被 1.9.36 及更早版本静默忽略）：所有代码块以仓库根为工作目录，统一 `data/...` 路径。
- 其他关键设置：`lang: zh`、`bibliography: references.bib`、Quarto 搜索（Fuse.js 对无空格中文短语效果需实测；标题/关键词保留英文术语兜底）、`repo-actions: [edit, source]`（不用 issue，避免学生身份暴露）、Open Graph 分享图、`favicon`、每页 `description`、`code-copy`、`toc`、`link-external-newwindow`、`page-footer: {left, right}`。
- `execute.warning` 保持 `true`（教学警告有意义，按块关闭有意的警告）；`message: false`。
- 侧栏用命名 id + `lectures/_metadata.yml`（`sidebar: lectures-nav`）；`slides/_metadata.yml` 放 `reference-doc`、`slide-level: 2`、`fig-dpi: 200` 与图尺寸（`fig-width/fig-height` 在 `format.html` 中不作用于 pptx）。
- `project: post-render: scripts/postrender.py`（读 `QUARTO_PROJECT_OUTPUT_FILES`：页脚/页码注入、PPTX 检查与打包）。
- `_quarto.yml` 骨架（草案）：

```yaml
project:
  type: website
  output-dir: _site
  execute-dir: project
  post-render: scripts/postrender.py
website:
  title: "R语言数据分析"
  site-url: https://csu-dbi.github.io/bioinfo-r4ds-2027/
  repo-url: https://github.com/CSU-DBI/bioinfo-r4ds-2027
  repo-branch: main
  repo-actions: [edit, source]
  favicon: assets/img/favicon.png
  image: assets/img/og-card.png
  navbar: { ... }        # §4.3，由 schedule.yml 生成
  sidebar:
    - id: lectures-nav
      style: docked
      contents: { ... }  # 由 schedule.yml 生成；禁止 contents: auto
  page-footer:
    left: "© 2027 中南大学 · 生物医学信息系"
    right: "[内容 CC BY-NC-SA 4.0 · 代码 MIT](license.qmd)"
  search: true
  open-graph: true
format:
  html:
    theme:
      light: [cosmo, styles/course.scss]
      dark: [darkly, styles/course-dark.scss]
    css: styles/components.css
    toc: true
    toc-location: right
    code-copy: true
    fig-width: 7.5
    fig-height: 5
execute:
  freeze: auto
  echo: true
  warning: true
  message: false
bibliography: references.bib
lang: zh
```

### 5.2 R 依赖与数据

- **依赖清单**：`DESCRIPTION`（含 `Package`/`Version`/`Imports`，列 CRAN + Bioconductor 包），CI 用 `r-lib/actions/setup-r-dependencies@v2`（pak + Posit Package Manager 二进制 + 缓存）安装；本地 `pak::pak()` 或 `Rscript -e 'devtools::install_deps(dependencies = TRUE)'`。
- **最小依赖原则**：页面只用课程必需的包；重依赖（DESeq2、edgeR、clusterProfiler、GenomicRanges、SummarizedExperiment、ComplexHeatmap 等）集中在 M4；能选轻量数据包就用；大注释包延至 P4 或改用预计算 `.rds`。
- **R/Bioconductor 版本**：本地与 CI 固定 **R 4.5.2**（`r-version: '4.5.2'`，不以 release 漂移）；`extra-packages` 显式加 `BiocManager`、`sessioninfo`、`knitr`、`rmarkdown`；Bioc 包指向 PPM 对应平台的 Bioconductor 二进制快照（避免源码编译 30+ 分钟）；用 `renv.lock` 或 PPM snapshot 锁定；CI 日志打印 `BiocManager::version()` 与 `sessionInfo()`；`setup-r-dependencies` 缓存；job `timeout-minutes: 45`。
- **数据**：`data/` 入库（每个数据集小，合计 < 50 MB）+ `data/README.md` 出处/许可/URL/获取日期；`data-raw/` 放获取脚本；构建期不联网。
- **S19 前准备**：开学两周前发布 Bioconductor 预装/离线包脚本（`guides/setup.qmd`）；课堂提供已建好的 `SummarizedExperiment` 兜底对象，避免 45′ 课堂装包。
- **`_freeze/`**：不入库（本地缓存）；CI 全量执行。

### 5.3 仓库结构与命名

见 `AGENTS.md` §3.1、§3.3。要点：`lectures/` 与 `slides/` 同名成对；`modules/` 5 页；`assignments/` 含变体库；`scripts/` 以 Python 3.13 编写（stdlib + PyYAML + python-pptx + beautifulsoup4 + pypdf；可访问性门用 Playwright + axe-core）；`templates/`（新讲脚手架）为规划目录，尚未建立；当堂任务完整答案不在公开仓库维护（私有教学空间，见 evaluation-report §11.2）。

### 5.4 PPTX 生成细节

- 模板：`assets/slides/reference.pptx` 是**受控设计资产**——用 Quarto 自带 Pandoc（`quarto --paths` 推得 `bin/tools/<arch>/pandoc --print-default-data-file reference.pptx`，不要用系统 Pandoc）导出基底，PowerPoint 精修 + `scripts/patch_reference_pptx.py` 做 raw XML 补丁（主题色、`a:ea` 中文字体、`p:txStyles`、母版；python-pptx 无公开 API 改这些）；保留 11 个标准版式名并用 sample deck 逐一验证。
- 幻灯片源：`slides/lecture-XX-<slug>.qmd` + `slides/_metadata.yml`（`reference-doc: ../assets/slides/reference.pptx`、`slide-level: 2`、`fig-dpi: 200`、图尺寸约 `8×4.5`）。
- 输出：`_site/slides/lecture-XX-<slug>.pptx`（随网站部署，可下载）。
- 后处理：`scripts/postrender.py`（`project: post-render`，读 `QUARTO_PROJECT_OUTPUT_FILES`）注入页脚/页码、检查图片 `descr`/notes 覆盖/TODO、把全部 PPTX 打包为 zip（须在 `quarto render` 之后运行，在 `validate_build.py` 与 artifact 上传之前）。
- 抽检：CI 可选 LibreOffice headless（`fonts-noto-cjk`，fontconfig 将 YaHei 别名到 Noto Sans CJK）把 3 个抽样页面转 PNG；Phase 1 在真实投影/机房 Windows 机器上验证。

### 5.5 数据与素材的版权

- 分层许可：文字/讲义/幻灯片/网站设计与图 CC BY-NC-SA 4.0；代码（R 代码块、Python 脚本、模板、`data-raw/`）MIT；`license.qmd` 写明分层。第三方素材逐一登记在 `assets/figures/CREDITS.md` 与 `data/README.md`；未核实许可标「待核实」。
- 参考书只引用、不复制正文；RBiocBook（CC BY 4.0）若复用图/段须署名；R4DS（CC BY-NC-ND）、R4BDS（CC BY-NC-ND）、MSMB、PH525x 仅引用与参照（不复制、不翻译、不改写）。
- 校徽 `csu_logo.png` 与教师照片 `wsx.jpeg`：使用前确认授权，放 `assets/img/` 并在 `about.qmd` 说明；**不纳入 CC 许可**。
- 隐私：学生提交物（作业、AI 声明、同伴互评记录）不进公开仓库；优秀作品展示须书面同意并去标识；公开页面不出现姓名、学号、成绩；`repo-actions` 不用 issue。

---

## 6. 质量保障与 CI/CD

### 6.1 QA 脚本（`scripts/`）

| 脚本 | 运行时机 | 关键断言 |
|---|---|---|
| `validate_curriculum.py` | 静态，PR 最快反馈 | 32 讲编号连续；`syllabus.yml` 20 条全覆盖且顺序一致；**逐条**比对大纲实践学时 × 45（`formal_lab` 合计 720）；总 practice=1230；每讲 `lecture+practice=90`；S01–S31 实践占比 ∈[0.30,0.50]；S32 `exception: true` 且 practice=90；当堂交付物非空；每条 LO 至少被 1 个交付/checkpoint/大作业/期末蓝图覆盖；解析 `docs/design/alignment-matrix.md` §3，逐讲核对 LO 编号集合、当堂交付物与考核映射 |
| `validate_content.py` | 静态（逐行正则，跳过代码块/YAML） | frontmatter 与 schedule 完全一致（含标题、`syllabus_item`、`formal_lab`、`deliverable`、LO 编号集合）；9 个必备二级标题及顺序；标题层级不跳级；唯一 `## 核心概念` 且 `###` 概念 ≤5、2–3 个含五锚点，概念数与幻灯片 `# 概念 N` 节数一致；≥3 条可测量目标且动词-层级匹配；误区 ≥3 且带来源；`## 自测` 3–5 题；`## 延伸阅读` 带标签；无 TODO/TBD/占位；图片块必须带非空 `#| fig-alt` 与 `#| label: fig-lXX-…`；`eval: false` 为 `#| eval: false # 原因: …`；引用 key 在 `references.bib`（排除 `fig-/tbl-/eq-/sec-` 与邮箱）；实践代码只读 `data/` 或包内数据；30′ 实践恰为 1 个当堂任务，45′ 任务的计时子步骤之和等于任务时长；幻灯片继承 `slides/_metadata.yml` 的 pptx 模板与尺寸，代码 ≤12 行、每页 ≤5 条要点 |
| `validate_build.py` | 渲染后 | `_site` 有 32 个讲义 HTML 与 32 个 PPTX；pptx 合法 zip、python-pptx 可打开、15–28 页、**内容页备注覆盖率 100%**（除 Title Slide/Section Header）；无残留 `.qmd` href；每页 PPTX 下载链接可达；模块页主内容链接到全部对应讲次；扫描全部 HTML、EPUB（xhtml/opf）与 PDF（URI 注释）中的站内绝对 URL，确认 `_site` 本地目标存在；TODO/TBD 扫描覆盖 notes；`sitemap.xml`/`search.json` 存在；内部链接交给 lychee（单点负责），脚本只查本地下载文件 |
| `gen_nav.py` / `check_deps.py` | 静态 | 侧栏由 `schedule.yml` 生成并 `--check` 比对；扫描学生材料中的 `library()`/`require()` 与 `pkg::`，与 `DESCRIPTION` 对账，并核对环境验收预装清单 |
| `check_variants.py` | 静态 | A1/A2 共 54 个变体：ID/数量/分轨；A1 Track B 仅单预测变量简单回归；Track A 扰动命中模型变量并使模型样本量下降；Track C 9 个设计非仅种子重复；A2 Track B 使用含 `functional_class` 的 240 基因 × 90 峰数据；Track D 四个变体对应 4 篇不同候选；本地数据文件存在 |
| `check_a11y.py` | 渲染后（CI `a11y` job） | Playwright + axe-core 本地 HTTP 服务扫描：亮色全部页面、暗色代表页与全部 `book/` 页面；拦截未捕获 JS 错误；`region` 规则豁免 Quarto 隐藏跳转链接，其余违例失败 |
| `postrender.py` | post-render | 读 `QUARTO_PROJECT_OUTPUT_FILES`；页脚/页码注入、图片 `descr`/notes/TODO 检查、PPTX zip 打包（须在 render 之后、validate/upload 之前） |
| `patch_reference_pptx.py` | 维护时 | raw XML 补丁主题/字体/版式；模板变更记录并重生成所有 deck |

> 脚本以 Python 3.13 实现（stdlib + `PyYAML`、`python-pptx`、`beautifulsoup4`、`pypdf`）；依赖固定于 `scripts/requirements.txt`，可访问性门另用 `scripts/requirements-a11y.txt`（`playwright==1.58.0`）与 `package.json`/`package-lock.json`（`axe-core@4.10.2`）。`validate_content.py` 目前是逐行正则而非 AST 解析，复杂结构（嵌套列表、表格内标题）以人工评审补足。`Makefile` 提供 `make check`、`make check-a11y` 与 `make unfreeze FILE=…`。

### 6.2 GitHub Actions（`.github/workflows/ci.yml`）

- 触发：`pull_request`（所有 PR）、`push`（main）、`workflow_dispatch`。
- 权限：默认 `contents: read`；deploy job 额外 `pages: write`、`id-token: write`。
- **workflow 级 concurrency**：`group: ${{ github.workflow }}-${{ github.ref }}`，`cancel-in-progress: ${{ github.event_name == 'pull_request' }}`（避免 PR 阻塞甚至取消 main 部署）；deploy job 级 `concurrency: {group: pages, cancel-in-progress: false}`。
- Jobs：
  1. `qa-static`（ubuntu-24.04，1–2 分钟）：checkout（`persist-credentials: false`）→ setup-python 3.13（`cache: pip`）→ pip install requirements → `gen_nav.py --check` → `check_deps.py` → `check_variants.py` → `validate_curriculum.py` → `validate_content.py`。
  2. `deps`（`timeout-minutes: 120`）：`setup-r@v2`（`r-version: '4.5.2'`；CRAN 二进制固定到 PPM 日期快照 `__linux__/noble/2026-12-31`，经 job 级 `RSPM` 环境变量传入，setup-r 检测到后直接沿用）→ 预装 BiocParallel（钉 `bioconductor.org/packages/3.24/bioc`，其 1.48 为纯 R；3.22 的 1.44.0 带 bundled boost 在 CI 编译器上编译失败）→ `setup-r-dependencies@v2`（`cache: false`，Linux 无 Bioc 二进制、源码编译整棵树 40–60 分钟）→ 显式 `actions/cache` 持久化 R 库（key 含 `hashFiles('DESCRIPTION')`）。
  3. `render`（needs: qa-static, deps；`timeout-minutes: 120`）：checkout → setup-r（同上）→ 恢复 R 库缓存 → `setup-r-dependencies@v2`（缓存命中时为空操作）→ `quarto-dev/quarto-actions/setup@v2`（固定 `1.11.10`）→ `fonts-noto-cjk` + 仓库自带 Latin 字体 `assets/fonts/ttf/` + `fc-cache -f` → setup-python 3.13 → `quarto check knitr` → `make render`（网站 + PPTX + 书籍）→ `make check-build` → `upload-artifact@v7`（`_site`，`retention-days: 7`）。
  4. `link-check`（needs: render）：checkout → **`download-artifact@v8`（name: site，path: `_site`）**→ `lycheeverse/lychee-action@v2`，`--offline --no-progress --root-dir ${{ github.workspace }}/_site _site` 只查站内链接（必须全部通过）。**外链**另设 `.github/workflows/external-links.yml`（`schedule` 每周 + `workflow_dispatch`，非阻断；去掉 `--offline`；exclude 以内联 `--exclude` 写在该 workflow 里并逐条注明原因，无单独的 `lychee.toml`）。
  5. `a11y`（needs: render）：checkout → download-artifact（`_site`）→ setup-python 3.13 + setup-node 22 → `pip install -r scripts/requirements-a11y.txt`、`playwright install --with-deps chromium`、`npm ci` → `python scripts/check_a11y.py`（亮色全部页面 + 暗色代表页/书籍页，阻断）。
  6. `deploy`（needs: [render, link-check, a11y]；`if: github.event_name == 'push' && github.ref == 'refs/heads/main'`；`environment: {name: github-pages, url: …}`；job 级 `concurrency: pages`）：download-artifact → `actions/configure-pages@v6` → `actions/upload-pages-artifact@v5`（path `_site`）→ `id: deployment` + `actions/deploy-pages@v5`。
- 分支保护：main 要求 `qa-static`、`render`、`link-check`、`a11y` 通过；**Pages Source 须在仓库 Settings→Pages 手动设为 GitHub Actions**（`configure-pages` 的 `enablement` 需 administration 权限，`GITHUB_TOKEN` 没有）；仓库为 Public，Actions 分钟不受限。
- 安全：公开仓库**不用 `pull_request_target`** 执行 fork 代码；第三方 action 按 commit SHA 固定并启用 Dependabot；PR job checkout 设 `persist-credentials: false`；不写入任何密钥，只用 `GITHUB_TOKEN`。
- 缓存与耗时：R 包缓存由显式 `actions/cache`（deps → render）处理，`setup-r-dependencies` 内部缓存跨 job 不可靠故关闭；freeze 缓存仅限本地加速（不入库）；CI 全量冷构建约 10–15 分钟（网站）+ 10–15 分钟（书籍）；控制 `fig-dpi` 与图片体积（Pages 站点约 1 GB 限制）。

### 6.3 本地开发与验证

- 环境：R 4.5.2、Quarto 1.11.10（2026-12-30 升级，内置 Pandoc）、Python 3.13、`pip install -r scripts/requirements.txt`；可访问性门另需 Node.js 22、`npm ci`、`pip install -r scripts/requirements-a11y.txt` 与 `python -m playwright install chromium`。
- 常用命令见 `AGENTS.md` §4.1；单页迭代：`quarto render lectures/lecture-01-r-and-rstudio.qmd --to html`；单份 PPT：`quarto render slides/lecture-01-r-and-rstudio.qmd --to pptx`；改数据/共享 R 后本地缓存自动失效（freeze 按内容哈希不跟踪数据/R，故无须手动 unfreeze；`make unfreeze` 保留为强制单页重算工具）。
- Preview：`quarto preview`；检查 `_site/slides/*.pptx` 可直接用 PowerPoint 打开；不手动编辑 `_site/` 或已生成的 `.pptx`。

---

## 7. 实施路线图

> 以「垂直切片」推进：每一讲完整通过质量门后再下一讲；每批完成后由独立评审代理（教学法 + 学科 + 技术）抽查，再合并。

| 阶段 | 内容 | 交付物 | 验收标准 | 预估 |
|---|---|---|---|---|
| **P0 基础设施** | `_quarto.yml`、样式骨架、首页骨架、`_data/syllabus.yml`（含 `level`）、`_data/schedule.yml`（含 `lo`、`formal_lab`）、`docs/design/alignment-matrix.md`、`DESCRIPTION`、`references.bib`、`templates/`、`scripts/`（校验脚本 + `postrender.py`）、`Makefile`、`ci.yml`（含 `external-links.yml`）、`reference.pptx` v0 + `patch_reference_pptx.py`、`slides/_metadata.yml`、`lectures/_metadata.yml`；仓库 Settings→Pages 源设为 GitHub Actions | 可部署的空骨架 + 全绿 CI | Pages 上线；`make check` 通过；PPTX 模板可生成样例 | 0.5–1 天 |
| **P1 黄金样板** | S01–S02 完整讲义+实践+幻灯片；首页高保真视觉；讲义页模板定稿；PPTX 模板定稿（真实投影/Windows 机房机器验证）；`guides/setup.qmd`（第 0 讲验收） | 2 讲样板 + 视觉定稿 | 负责人确认首页/讲义/PPT 风格；`validate_*` 全绿；**提交平台（D8）必须在 P1 前确定** | 1–2 天 |
| **P2 M1–M2** | S03–S11（9 讲）讲义+实践+幻灯片；`guides/quarto.qmd`、`git.qmd` | 11/32 讲 | 每讲 DoD；批次评审通过 | 3–4 天 |
| **P3 M3** | S12–S18（7 讲） | 18/32 讲 | 同上 | 2–3 天 |
| **P4 M4** | 数据准备（airway 等登记）；S19 前两周发布 Bioconductor 预装/离线包；S19–S28（10 讲） | 28/32 讲 | 同上；重包构建稳定；Bioc 二进制可用 | 4–5 天 |
| **P5 M5 + 考核** | S29–S32（机器学习、单细胞、空间组学）；`assignments/`（1、2、rubrics、variants、templates）；根目录 `ai-policy.qmd`；`assessment.qmd`；`guides/submit.qmd`、`ai-learning.qmd`、`faq.qmd`；期末样题 20 道（考前自测） | 32/32 讲 + 全套考核文档 | 大作业评审通过；网站导航完整 | 2–3 天 |
| **P6 打磨发布** | 首页/模块页/资源/术语表/关于/许可；替代文本与链接全检；可选书籍导出（PDF/EPUB）；全量 PPTX 打包；tag `v1.0`；可选 Zenodo DOI | v1.0 | 全站链接 0 错；32 PPTX 合法；CI 全绿 | 2–3 天 |

**内容生产工作流（每讲/每批）**：

1. 从 `curriculum-map.md` 与 `schedule.yml` 生成「写作简报」（本讲大纲条目、重点难点、时间预算、实践任务、素材来源）。
2. 写作代理产出：`lectures/lecture-XX-*.qmd` → `slides/lecture-XX-*.qmd`。
3. 跑 `make check`（静态校验）。
4. 独立评审代理（教学法 + 统计/生信事实 + R 代码可运行）返回问题清单。
5. 修订直至全绿；负责人抽查 1–2 讲/批。
6. 合并；CI 全量执行并部署。

---

## 8. 风险与对策

| 风险 | 影响 | 对策 |
|---|---|---|
| 大纲/学时映射偏差 | 不满足「完全匹配」 | `syllabus.yml` + `schedule.yml` + `validate_curriculum.py` 机器校验（**逐条**比对大纲实践学时 × 45，不仅查总和）；映射表公示于 `syllabus.qmd` |
| 每讲内容过载、实践时间被挤占 | 30–50% 实践流于形式 | 硬性时间预算（frontmatter）；**概念预算**（60′ 讲 ≤4 核心概念、45′ 讲 ≤3，其余知晓级）；课堂实践 30′ 1 个当堂任务（可另加 5′ 微实践）、45′ ≤3 任务；有验收标准与出口卡 |
| 学生用 AI 代做 | 学习效果下降 | 当堂交付物；当堂任务答案不公开（教师版）；同构不同数据；变体参数化；全员书面代码解释 + 教师随机抽查 20%–30% 附件重跑核验；过程证据；AI 声明；课堂设备规则（只开 RStudio 或关闭 AI 的 Positron 与课程网站） |
| 难度档/Track 不等值、变体扰动不同 | 评分不公平 | 统一 100 分 rubric；共同核心 + 可选进阶挑战；扰动参数固化在变体库并由 `check_variants.py` 校验；中间检查点（教师版核对表）；每 Track 样例双教师校准 |
| R/Bioconductor 依赖重、CI 慢/易挂 | 构建失败 | 最小依赖；固定 R 4.5.2 + PPM Bioc 二进制快照；`DESCRIPTION`+pak 缓存；`timeout-minutes: 45`；重包延至 P4；页面独立可渲染 |
| freeze 缓存漂移 | 发布旧结果 | 缓存不入库（2026-12-29 修订），CI 全量执行源文件，结构性消除漂移；`make unfreeze` 保留为本地强制重算工具 |
| 构建期联网失败 | 渲染不稳定 | 数据本地化；禁止代码块下载；`data-raw/` 离线脚本 |
| PPTX 跨平台字体/版式走样 | 投影效果差 | 模板受控资产 + XML 补丁（`a:ea` 设 YaHei）；字号下限（正文 ≥24pt）；代码行数上限；post-render 注入页码/页脚；CI 校验页数/备注；Phase 1 真实验证 |
| 讲义与幻灯片/进度表漂移 | 不一致 | frontmatter ↔ schedule ↔ alignment-matrix 机器比对；导航/时间条由 `schedule.yml` 生成；slide 复述讲义目标与实践任务 |
| 版权/学术不端（引用/图片） | 法律与声誉 | 原创写作；引用规范；素材许可登记（未核实标「待核实」）；R4DS 仅借鉴不改编；评审代理查重式抽查 |
| 隐私（学生数据、公开 issue） | 合规与信任 | 学生提交物不进公开仓库；展示须书面同意并去标识；`repo-actions: [edit, source]`；公开页无姓名学号成绩 |
| 仓库膨胀（_freeze、图、数据） | 克隆慢 | 数据 < 50 MB；图压缩；`_freeze` 只留文本/必要图；避免入库大二进制；Pages 1 GB 限制 |
| 维护人力不足 | 内容陈旧 | 模板化 + 脚本化 + AGENTS.md + CI 自动检查；每讲改动只改一处事实源 |
| 站点无障碍/可访问性 | 部分学生无法使用 | 替代文本（对象 + 结论）、不只靠颜色编码、文本等价物、键盘可操作、WCAG AA、系统中文字体、`lang: zh`、CI 可访问性检查 |
| 链接失效（外链） | 学习体验 | 站内链接 lychee `--offline` 阻断；外链每周非阻断检查 + allowlist 逐条记录；优先官方稳定链接 |
| 学校政策变化/学期日历 | 排课变化 | `schedule.yml` 单点更新；页面自动生成；保留缓冲周建议 |

---

## 9. 待与课程负责人确认的决策

| # | 决策 | 状态（2026-12-28 负责人反馈后） |
|---|---|---|
| D1 | **S32 例外**（按大纲第 20 项 1 讲课 + 3 实践 → S31 45′ 讲授 + 45′ 实践、S32 90′ 空间转录组工作坊实践） | ✅ 已确认：接受例外，`exception: true`；`formal_lab` 逐条=90 |
| D2 | 32 讲拆分粒度与标题；20 条 `level` 归类 | ✅ 已确认：**32 讲拆分终审通过**（`curriculum-map.md` 固化为 `schedule.yml` 基准）；层级 3→掌握、8/13/16/17/18→理解（熟悉工具）、12/15→理解（熟悉工具）、10/11/19→了解（按大纲原文） |
| D3 | 大作业完成方式与变体规则 | ✅ 已确认：A1 个人 / A2 2–3 人小组；各 10%；学号映射默认 + 自选 + 兜底，计划提交前可换 1 次；**时间线复核后调整为 S29 计划、S31 课后书面进度检查**；2027-01-01 起 A2 改为提交后教师评分，不安排课堂汇报与答辩（见 evaluation-report §12） |
| D4 | 难度激励：统一 100 分 rubric + 可选进阶挑战 | ✅ 未异议，按默认执行 |
| D5 | 开课学期、周历与班额 | ✅ 已确认：2027 年春季学期；约 24 人；16 周 × 2 次/周 |
| D6 | 视觉方向：网站「实验记录本 × 数据图谱」、PPT「纸感极简 + 中南红克制点缀」 | ✅ 已确认按默认方向；P1 仍出高保真样板供观感确认（不换方向） |
| D7 | 许可证分层：文字/图/幻灯片 CC BY-NC-SA 4.0；代码/模板 MIT | 🔶 未异议，按默认执行（许可页成稿时再确认一次） |
| D8 | 提交方式 | ✅ 已定：大作业主件为**纸质报告**；电子附件（源码/代码/数据说明/AI 声明/书面代码解释，**无录屏**）**经课程邮箱提交**，邮箱与命名规范开班前公布；当堂交付当堂提交 |
| D9 | 校徽与教师照片复用授权；是否需要新课程 logo | ✅ 按默认执行：取得授权后复用（不纳入 CC 许可），另设计课程文字标识 |
| D10 | 全部 PPTX 打包 zip；PDF/EPUB 书籍版 | ✅ 均做（zip 随 CI 产出，书籍版在 P6） |
| D11 | 期末上机规则 | ✅ 已确认：可用 R 自带帮助（含离线包文档）；**禁带任何电子产品与手写材料**（考试机除外） |
| D12 | AI 政策与课堂设备规则 | 🔶 未异议，按默认执行（`ai-policy.qmd` 成稿时再确认） |

---

## 10. 附：关键文件草案

### 10.1 `_data/schedule.yml` 条目结构（示例）

```yaml
- session: 1
  slug: r-and-rstudio
  title: "R 工作台：环境、工具与向量"
  module: 1
  syllabus_item: 1
  time: { lecture: 60, practice: 30, formal_lab: 0 }
  deliverable: "可运行的 R 脚本、Quarto 渲染页、本地 Git 提交 + 1 句反思"
  lo: [LO1-1, LO1-2, LO1-3, LO1-4]
  keywords: [R, RStudio, Positron, Quarto, Git, vector, reproducible-report]
  source: { lecture: lectures/lecture-01-r-and-rstudio.qmd, slides: slides/lecture-01-r-and-rstudio.qmd }
```

### 10.2 讲义 frontmatter 与幻灯片 frontmatter（示例）

```yaml
# lectures/lecture-01-r-and-rstudio.qmd
---
title: "第 01 讲 · R 工作台：环境、工具与向量"
subtitle: "从环境验收到 RStudio/Positron、Quarto 与 Git 的第一步"
session: 1
module: 1
syllabus_item: 1
time: { lecture: 60, practice: 30, formal_lab: 0 }
deliverable: "可运行的 R 脚本、Quarto 渲染页、本地 Git 提交 + 1 句反思"
lo: [LO1-1, LO1-2, LO1-3, LO1-4]
keywords: [R, RStudio, Positron, Quarto, Git, vector, reproducible-report]
---
```

```yaml
# slides/_metadata.yml（公共选项）
format:
  pptx:
    reference-doc: ../assets/slides/reference.pptx
    slide-level: 2
    fig-dpi: 200
    fig-width: 8
    fig-height: 4.5

# slides/lecture-01-r-and-rstudio.qmd
---
title: "第 01 讲 · R 工作台：环境、工具与向量"
subtitle: "R语言数据分析 · 中南大学生物医学信息系"
format: pptx
---
```

### 10.3 CI 工作流骨架（草案，实施时细化并改为 SHA 固定）

```yaml
name: CI
on:
  pull_request:
  push: { branches: [main] }
  workflow_dispatch:
permissions: { contents: read }
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
jobs:
  qa-static:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with: { persist-credentials: false }
      - uses: actions/setup-python@v7
        with: { python-version: '3.13', cache: pip }
      - run: pip install -r scripts/requirements.txt
      - run: python scripts/validate_curriculum.py && python scripts/validate_content.py
  render:
    needs: qa-static
    runs-on: ubuntu-latest
    timeout-minutes: 45
    steps:
      - uses: actions/checkout@v7
        with: { persist-credentials: false }
      - uses: r-lib/actions/setup-r@v2
        with: { use-public-rspm: true, r-version: '4.5.2' }
      - uses: r-lib/actions/setup-r-dependencies@v2
        with:
          cache: true
          extra-packages: any::BiocManager, any::sessioninfo, any::knitr, any::rmarkdown
      - uses: quarto-dev/quarto-actions/setup@v2
        with: { version: '1.11.10' }
      - run: sudo apt-get update && sudo apt-get install -y fonts-noto-cjk && fc-cache -f
      - run: quarto check knitr
      - run: quarto render
      - uses: actions/setup-python@v7
        with: { python-version: '3.13', cache: pip }
      - run: pip install -r scripts/requirements.txt && python scripts/validate_build.py
      - uses: actions/upload-artifact@v7
        with: { name: site, path: _site, retention-days: 7 }
  link-check:
    needs: render
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with: { persist-credentials: false }
      - uses: actions/download-artifact@v8
        with: { name: site, path: _site }
      - uses: lycheeverse/lychee-action@v2
        with: { args: '--offline --no-progress --root-dir ${{ github.workspace }}/_site _site' }
  deploy:
    needs: [render, link-check]
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: { name: github-pages, url: ${{ steps.deployment.outputs.page_url }} }
    concurrency: { group: pages, cancel-in-progress: false }
    permissions: { pages: write, id-token: write }
    steps:
      - uses: actions/download-artifact@v8
        with: { name: site, path: _site }
      - uses: actions/configure-pages@v6
      - uses: actions/upload-pages-artifact@v5
        with: { path: _site }
      - id: deployment
        uses: actions/deploy-pages@v5
```

> 注：上述为规划草案，实施时以实际验证过的版本为准（action 主版本按 2026-12 查询为 checkout@v7、setup-python@v7、upload-artifact@v7、download-artifact@v8、configure-pages@v6、upload-pages-artifact@v5、deploy-pages@v5，并改为 commit SHA 固定）；外链检查另设 `external-links.yml`（`schedule` + `workflow_dispatch`，非阻断）。

---

*文档版本：v0.1（2026-12-28）｜修订记录见 `docs/design/evaluation-report.md`*
