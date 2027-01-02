# AGENTS.md — 《R语言数据分析》课程仓库协作规范

> **面向对象**：AI 编程助手（Claude Code、Codex、Gemini CLI、Cursor 等）与人类协作者。
> **仓库**：`CSU-DBI/bioinfo-r4ds-2027`｜**课程**：280520Z10《R语言数据分析》（R for Data Science）
> **课程网站**：<https://csu-dbi.github.io/bioinfo-r4ds-2027/>
> **文档状态**：v0.7（2027-01-02，考核评分细则、变体库校验与 QA 门同步）。完整设计与取舍依据见 `docs/design/repository-plan.md`，32 讲课程地图见 `docs/design/curriculum-map.md`，评审与决策记录见 `docs/design/evaluation-report.md`。

---

## 1. 使命与硬约束

**一句话使命**：为中南大学生物信息学专业大二学生打造一门**以解构概念与原理为核心、以示例/实例驱动为骨架、每次课 30%–50% 时间动手实践**的 R 数据分析课程。课程网站、可出版级详细讲义与可微调 PPTX 课件，全部由本仓库的单一事实源自动构建。

### 1.1 关键事实（不得擅自更改）

| 项目 | 值 |
|---|---|
| 课程名称 / 英文名 | R语言数据分析 / R for Data Science |
| 课程编号 / 学分 | 280520Z10 / 4.0 |
| 总学时 | 64 学时（48 讲课含研讨 + 16 实践）；1 学时 = 45 分钟 |
| 编排 | **32 次课，每次 2 学时 = 90 分钟**（大纲中 4/6 学时的条目拆为 2/3 次课） |
| 授课对象 | 生物信息学专业（大二为主）、生物医药类智慧创新班 |
| 授课学期 / 班额 | 2027 年春季学期；约 24 人（小班；大作业 2 按 2–3 人小组设计，提交后教师评分，不安排课堂汇报） |
| 课程负责人 | 王诗翔；教学团队：王诗翔、张伟、刘可夫、刘雪飞及课程组教师 |
| 考核 | 期末闭卷上机考试 40%｜两次大作业（课程项目/期中考核）20%｜课堂表现 10%｜平时作业 30% |
| 内容边界 | 官方教学大纲的 20 条教学内容，**不增删主题、不改变顺序、不改变官方学时** |

### 1.2 事实源优先级（冲突时以高优先级为准）

1. **官方教学大纲**：网站 `syllabus.qmd`（逐字转写，公开）。原件是否入库由课程负责人决定；若入库放 `docs/reference/syllabus/` 并标注只读（公开仓库注意个人信息）
2. **`_data/syllabus.yml`**：结构化官方大纲（只读，不得改写语义）
3. **`_data/schedule.yml`**：32 讲唯一排课清单（讲次、标题、slug、模块、对应大纲条目、时间预算、当堂交付物）
4. **`docs/design/curriculum-map.md`**：课程地图与素材映射
5. 页面 frontmatter 与正文

> 发现任何不一致：**停下来、报告冲突、等待裁决**，不要自作主张改大纲或改学时。

---

## 2. 教学设计不变量（`scripts/` 中的 QA 会强制检查）

### 2.1 90 分钟时间模型

每一讲 90 分钟 = `lectureMin`（教师讲授/演示/点评）+ `practiceMin`（学生实践）。两者之和必须为 90 分钟。

- **实践占比硬规则**：S01–S31 的 `practiceMin / 90` 必须落在 **30%–50%**（即 27–45 分钟；本项目取 30 或 45 分钟）。
- **唯一例外 S32**：按大纲第 20 条「单细胞与空间组学」（4 学时 = 1 讲课 + 3 实践）安排 S31 = 45′讲授 + 45′实践，S32 = 90′全部用于空间转录组工作坊。`schedule.yml` 中标注 `exception: true`。
- **正式上机学时（16 学时 = 720 分钟）**：`formalLabMin` 逐条加总必须等于 720 分钟；它计入 `practiceMin`。
- 其余 `practiceMin` 是嵌入在「讲课（含研讨）」中的随堂实践（讲练结合），不改变大纲的 48/16 学时划分。
- 全课程 `practiceMin` 合计 1230 分钟（约 27.3 学时，42.7%），其中正式上机 720 分钟、随堂实践 510 分钟。
- **当堂交付物（deliverable）**：每一讲必须有学生在课堂内完成并提交的产出（代码、图表、报告片段或检查表）。**不得把作业拖到课后**；课后只允许预习、延伸阅读与选做挑战。**大作业在课外完成**，不受此限。
- **补交与豁免**：因病、事假或设备故障未能当堂提交可补交；另设每学期 2 次自助延后提交（无需说明理由）。规则写入 `assessment.qmd`，并在第一讲公布。
- **考核衔接**：当堂交付物全部必交，按完成度（0/0.5/1）计入课堂表现的一部分（当堂交付完成度 5%）；课堂表现另 5% 按课堂提问、小组讨论、案例分析参与度评定；平时作业（30%）= 16 次 checkpoint（每 2 讲 1 次：S02、S04、…、S32，从相邻两讲当堂交付中抽 1 个验收点，去掉最低 2 次，20%）+ 2 次模块综合小任务（S11、S28 当堂交付物，各 5%，共 10%）。细则与缓考、复核申诉见 `assessment.qmd`。

### 2.2 讲义页面必备结构（详细讲义 = 未来出版图书的章节）

每份 `lectures/lecture-XX-<slug>.qmd` 必须依次包含以下二级标题（QA 检查）：

1. `## 本讲导读` — 真实问题/动机/与前文的联系
2. `## 学习目标` — 3–5 条可测量目标（Bloom 动词：解释、区分、计算、实现、诊断、评价）
3. `## 时间安排` — 由 frontmatter 渲染的 90 分钟时间表
4. `## 核心概念` — 唯一二级标题，其下 `###` 概念 ≤5 个：2–3 个核心概念用五步（情境/直觉/定义/示例/边界），其余知晓级用「定义–示例–边界」
5. `## 课堂实践` — 30%–50% 的动手任务（含任务目标、提示、验收标准、自检清单、当堂交付物、提交说明；示例/自测的参考答案用 `<details>` 折叠，当堂交付任务的完整答案由课程组在私有教学空间维护，不放进公开仓库，见 evaluation-report §11.2）
6. `## 常见误区` — 至少 3 条「误区 → 为什么错 → 正确理解」
7. `## 小结` — 不超过 5 条可复述要点
8. `## 自测` — 3–5 道自测题（答案用 `<details>` 折叠）
9. `## 延伸阅读` — 标注出处；每条标注「必读/选读/中文替代/预计耗时」

> 课堂实践任务须与讲义示例**同构但不同数据**（数据切片、变量、阈值或随机种子至少一项不同）；折叠答案前注明「先独立尝试 5 分钟再展开」。实践任务输入统一来自 `data/` 或 R 包数据，不依赖其他讲次的内存对象（允许读取前序讲次保存的数据快照，如 `data/pheno_clean.csv`）。

页面顶部/底部须有：本讲 PPTX 下载链接、上一讲/下一讲导航、所属模块链接。

### 2.3 概念解构五步（讲清楚，而不是讲完）

1. **情境**：一个生物医学问题或数据现象——为什么需要这个工具
2. **直觉**：类比、几何或模拟，建立第一层理解
3. **定义**：符号、公式、前提条件（严谨但不堆砌）
4. **示例**：可运行 R 代码 + 真实输出 + 如何解读（示例驱动）
5. **边界**：假设何时不成立、常见误用、与相邻概念的区别

不得只给操作步骤而不讲原理；也不得只推公式而没有数据实例。

**两个层次**：每讲 **2–3 个核心概念**完成完整「概念解构五步」，正文用五个可见锚点（情境、直觉、定义、示例、边界）组织；其余知晓级概念用「定义–示例–边界」简写。每讲**核心概念总数控制在 3–5 个**；大纲要点较多时，把次要内容并入「延伸/选做」，不得堆成概念清单。

**教学深度按大纲分层**（`_data/syllabus.yml` 的 `level` 与 `docs/design/alignment-matrix.md`）：**了解** → 能辨认、举例、说出用途与边界；**理解** → 能解释、比较、正确使用模板；**掌握** → 能独立实现、诊断、评价。学习目标须写成可测量的「给定 X，能 Y，达到 Z」句式，动词与层级匹配；禁止裸用「理解/掌握」作为目标。

### 2.4 语言与写作风格

- 简体中文；用「你」称呼学生；清晰、克制、专业；不用营销语和感叹号堆砌。
- **无 AI 感红线（2026-12-29 负责人指令）**：中文书面表达须自然、具体、合乎中国读者的阅读习惯——禁用模板化排比与「首先/其次/最后」式空泛骨架、禁用堆砌的破折号与连续同构句、禁用「极大地/非常/旨在」等空洞修饰与英文直译腔；多用短句与具体数据说话，句式长短交错；每段一个观点、衔接靠内容不靠套话。批次评审将逐讲做「AI 感」专项检查（模板句式、空泛修饰、结构僵硬三类信号），发现即改。
- 术语首次出现写成「中文（English，可选缩写）」，如：多重检验校正（multiple testing correction）。术语表见 `glossary.qmd`。
- 每段只讲一个观点；优先使用表格、图示、代码与输出对照；讲义行文须达到未来成书质量（完整句子、有逻辑衔接、可脱离课堂独立阅读）。
- 科学严谨：区分相关与因果；说明假设与局限；不夸大结论；不编造数据、结果或引用。
- 涉及科研诚信处使用 `::: {.callout-important title="科研诚信"}`；大纲「思政元素」自然融入，不贴标签。
- 隐私：不得出现任何真实学生信息、未脱敏临床数据或受限数据。

### 2.5 代码与数据规范

- **R ≥ 4.5**（本地基准 4.5.2）；使用原生管道 `|>`；tidyverse 风格（`snake_case`、`<-`、不写 `T`/`F`）。
- 使用 `execute-dir: project`：所有数据路径从仓库根写起（如 `data/airway_counts.csv`）；禁止 `setwd()` 与绝对路径。
- 每一页必须能独立渲染（不依赖其他页面的对象）；包在页面顶部加载。
- 代码块必须可运行；`eval: false` 仅用于故意展示错误/对比/伪代码，须写成 `#| eval: false # 原因: …`；随机过程必须 `set.seed()`；单块运行时间 < 15 秒（唯一已记录例外：S27 `l27-enrichgo` 块首次调用 `enrichGO()` 约 15 秒，注释映射在包内部无法拆开，见 evaluation-report §11.2）；`execute.warning` 保持 `true`，按块关闭有意的警告。
- **构建期禁止联网**：不得在代码块中下载数据或安装包。数据来自 `data/` 或 R/Bioconductor 数据包；新数据须登记到 `data/README.md`（来源、许可、URL、获取日期、预处理脚本），预处理脚本放 `data-raw/`。
- 图：每图有替代文本（`#| fig-alt` 写清「对象 + 结论」，且不与图注同文；装饰图 `alt=\"\"`）与 `#| label: fig-lXX-<name>`；色盲友好配色且不只靠颜色编码；一图传达一个信息。
- 交叉引用：`#fig-lXX-...`、`#tbl-lXX-...`、`#eq-lXX-...`；文献引用使用 `@key`（`references.bib`）。不接受无出处的数据、论断与图片。

**可访问性验收（强规则）**：

- 每张内容图必须有替代文本（写清「对象 + 结论」，不写「图片1」，不与图注同文）；装饰性图片用空 alt（`alt=""`）。
- 信息编码不得只靠颜色：同时用形状、线型、直接标注或文字；配色需通过色盲友好校验。
- 时间条、进度、模块瓦片等视觉元素须有**文本等价物**；交互控件用语义化 `<a>`/`<button>` 且可键盘操作。
- 中文字体优先使用系统字体栈（`PingFang SC`/`Microsoft YaHei`/`Noto Sans SC`），网络字体需子集化；不得因字体加载拖垮机房网络体验。
- 深浅色模式对比度达到 WCAG AA；标题层级不跳级；链接文字可独立表意。
- 可访问性门：`scripts/check_a11y.py`（Playwright + axe-core）在本地 HTTP 服务上扫描亮色主题全部页面与暗色主题代表页（含全部书籍页），违例与未捕获 JS 错误一律阻断；CI 的 `a11y` job 与 `make check-a11y` 运行。`region` 规则豁免 Quarto 视觉隐藏的跳转链接，其余 WCAG 2.1 A/AA 与最佳实践规则全开。

### 2.6 幻灯片（PPTX）规范

- 每讲一份 `slides/lecture-XX-<slug>.qmd`，`format: pptx`；公共选项放 `slides/_metadata.yml`（`reference-doc: ../assets/slides/reference.pptx`、`fig-dpi: 200`、图尺寸）。模板是受控设计资产：PowerPoint 精修 + 可重跑的小型 XML 补丁脚本，保留标准版式名，主题设置 `a:ea` 中文字体（Microsoft YaHei）；页码/页脚由 post-render 脚本注入。
- **产物必须是 .pptx**（不允许用 revealjs/HTML 替代）；Quarto 网站项目会将其渲染到 `_site/slides/lecture-XX-<slug>.pptx`，并可从网站直接下载。
- **教师微调流程**：源 qmd 是唯一事实源。长期修改请改 qmd 后重新生成；下载后的一次性课堂微调版本不入库。
- 结构：封面（模板封面版式）→ 学习目标/路线图 → 3–5 个 `#` 分节 → 各节 `##` 内容页 → 课堂实践页（任务、时间、交付物）→ 小结 → 下一讲预告。
- 密度：每页 1 个核心观点；要点 ≤ 5 条；代码 ≤ 12 行且可读；**每张内容页必须有 `::: notes` 讲稿提示**（2–4 句：讲什么、提问什么、学生易错点），内容页备注覆盖率 100%（封面与分节页除外）。
- 视觉：只使用模板色板、字体与版式；图片只放 `assets/figures/`（带替代文本）；禁止纯文字墙；**正文字号 ≥ 24pt，代码 ≥ 16pt**；幻灯片代码注释用英文（避免中文字体回退导致换行）。
- 内容一致：学习目标、概念名称、实践任务必须与对应讲次的讲义一致；不得引入讲义之外的新知识。
- 每份 15–28 页（90 分钟课堂）；不得出现 `TODO`/`TBD`/占位文本。
- 渲染校验：`.pptx` 必须是合法 zip 包、可被 `python-pptx` 打开、页数达标、无占位符（CI 自动检查）。

### 2.7 两次差异化大作业（详见 `assignments/`）

- **大作业 1（期中，个人完成；S13 公布 → S15 提交计划 → S18 课堂交纸质报告 + 电子附件）**「综合数据分析报告」：覆盖 R 语言、统计基础与线性模型。方向可选（临床/表型数据、表达—表型关联、模拟研究、文献复现）；每位学生有可追踪的**变体编号**（学号映射默认 + 自选 + 系统分配兜底，变体数 ≥ 班额 × 1.3）；计划提交前（S15）可自助更换一次方向，无需理由；S19 开场 15′ 抽签问答（5 人 × 3′，计入讲授研讨）。
- **大作业 2（期末，2–3 人小组按大纲「分组完成」+ 个人贡献声明；S25 公布 Track A–D → S29 选定并交计划 → S31 课后书面进度检查 → 期末周截止终稿；提交后由教师按 rubric 评分，不安排课堂汇报与答辩）**「高通量数据分析项目**或**文献解读与批判性分析报告」：覆盖 Bioconductor、差异表达、富集、生存分析；机器学习（S29–S30）为延伸或 Track E（计划于 S30 后提交）。方向与变体规则同上（组级变体 ≥ 组数 × 1.3）。
- 两次大作业共同要求：**主件为纸质报告**（Quarto 渲染打印件，AI 使用声明附于报告附录之前（模板第 6 节））+ **电子附件经课程邮箱提交**（`.qmd` 源码、可运行代码、数据说明、**AI 使用声明**、书面代码解释；邮箱地址与命名规范开班前公布）+ 数据/变体编号；**代码解释与核验**（见下）。
- **代码解释与核验**：全员提交**书面代码解释**（关键代码段逐行/逐块说明，模板见 `assignments/templates/`）；大作业 1 按预先公布规则在 S19 开场做 15′ 抽签问答（5 人 × 3′，含 2 个追问）；大作业 2 不安排课堂汇报与答辩，教师随机抽查 20%–30% 电子附件实际重跑并对照书面代码解释核验；首次解释不清者给一次补充机会。
- **A2 个人维度计分**：前五个 rubric 维度（90 分）按小组报告评分、组内同分；「代码解释与核验」5 分与「AI 使用与诚信」5 分按每位成员签署的书面代码解释与 AI 使用声明单独评分。
- **评分**：统一 rubric、满分 100，不按难度封顶；题目分「共同核心 + 可选进阶挑战」（进阶挑战可作为加分项/挑战徽章，加分后单次大作业不超过 100 分）；缺 AI 使用声明——「AI 使用与诚信」维度 0 分并另扣 10 分（该项最多损失 15 分）；单次大作业最低记 0 分。
- 评分标准、变体库与模板：`assignments/` 目录；两项合计占课程总评 20%（各 10%）。

### 2.8 学术诚信与 AI 使用

**学生端三分法**（完整场景表、声明模板与申诉流程见根目录 `ai-policy.qmd`）：

| 场景 | 规则 |
|---|---|
| 课堂实践、当堂作业、期末上机考试 | **禁止**生成式 AI（课堂设备规则：只开 RStudio 或 Positron 与课程网站，Positron 须关闭 `ai.enabled` 与 `assistant.enabled`，手机入袋；考试闭卷、断网，可查 R 自带帮助与离线包文档，**禁带任何电子产品与手写材料**，考试机除外） |
| 大作业：理解概念、查语法、解释报错、润色文字、写注释 | **允许，需在 AI 使用声明中说明**（工具、用途、范围、核验方式、影响） |
| 大作业：直接提交 AI 生成的代码/文字/结论而不理解、伪造运行结果 | **禁止** |
| 发现违规 | 先约谈 + 一次补充解释机会；仍不能解释按学校学术诚信规定处理；公布申诉渠道 |

- **对 AI 助手本身**：不得伪造引用、数据或运行结果；所有代码示例必须实际运行通过；不确定的内容标注「待核实」而不是编造；不得为学生生成可直接提交的作业答案。

---

## 3. 站点与仓库架构（目标状态）

### 3.1 目录树

```text
bioinfo-r4ds-2027/
├── AGENTS.md                    # 本文件：AI 与协作者工作契约
├── README.md                    # 仓库说明、快速开始、在线地址
├── LICENSE                      # 内容 CC BY-NC-SA 4.0 + 代码 MIT（双许可）
├── _quarto.yml                  # 唯一 Quarto 配置（单项目网站）
├── _data/
│   ├── syllabus.yml             # 官方大纲结构化数据（只读）
│   ├── schedule.yml             # 32 讲唯一排课清单
│   ├── knowledge-graph.yml      # 先修关系图数据
│   └── teachers.yml             # 教学团队信息
├── index.qmd                    # 课程首页（全新设计）
├── schedule.qmd                 # 课程地图 / 32 讲进度总览
├── syllabus.qmd                 # 官方教学大纲（逐字转写 + 讲次映射）
├── assessment.qmd               # 考核方式总览
├── ai-policy.qmd                # AI 使用与学术诚信政策（场景表、声明模板、申诉）
├── resources.qmd                # 延伸资源
├── glossary.qmd                 # 术语表
├── about.qmd                    # 关于课程
├── teachers.qmd                 # 教学团队
├── knowledge-graph.qmd          # 32 讲先修关系图（键盘可操作）
├── downloads.qmd                # 书籍与课件下载入口
├── teaching-slides.qmd          # 课件总览与打包下载
├── ops.qmd                      # 运维与发布说明
├── license.qmd                  # 许可协议
├── modules/                     # module-01-...qmd ×5：模块导览页
├── lectures/                    # lecture-XX-<slug>.qmd ×32：详细讲义 + 课堂实践（_metadata.yml 绑定侧栏；R 符号链接到 ../R）
├── slides/                      # lecture-XX-<slug>.qmd ×32：PPTX 源 → 同名 .pptx（_metadata.yml 统一模板/尺寸）
├── book/                        # Quarto book 子项目：复用 lectures/ 源构建 HTML/PDF/EPUB（chapters/data/R 符号链接；typst/ 为 PDF 模板，cover.png 为 EPUB 封面）
├── assignments/
│   ├── index.qmd                # 两次大作业总览
│   ├── assignment-1.qmd         # 大作业 1（期中）
│   ├── assignment-2.qmd         # 大作业 2（期末）
│   ├── rubrics.qmd              # 评分标准
│   ├── variants/                # 变体库（variants-a1.csv 36 个、variants-a2.csv 18 个 + index.qmd）
│   └── templates/               # Quarto 报告模板
├── guides/                      # 第 0 讲环境验收、Quarto、Git、提交指南、FAQ
├── R/                           # 跨页复用的 R 辅助函数
├── data/                        # 教学数据集 + README.md（来源/许可）
├── data-raw/                    # 数据获取与预处理脚本（不参与渲染）
├── assets/
│   ├── slides/reference.pptx    # PPTX 母版（统一设计）
│   ├── figures/                 # R 生成图片 + RStudio 截图 + CREDITS.md
│   ├── fonts/                   # 自托管 WOFF2 / TTF 子集、OFL 许可与 README
│   ├── includes/                # motion.html / giscus.html / busuanzi.html 注入片段
│   └── img/                     # 标识、教师照片、社交分享图
├── styles/                      # course.scss / course-dark.scss / components.css / fonts.css / book.scss
├── scripts/                     # 校验与辅助脚本（Python + sec-refs.lua），依赖见 requirements*.txt
├── docs/
│   ├── design/                  # 规划、课程地图、一致性矩阵、评估报告
│   └── reference/syllabus/      # 官方大纲 v3 转写（只读）
├── references.bib
├── DESCRIPTION                  # R 依赖清单（CI 用 pak 安装）
├── package.json / package-lock.json  # 可访问性 QA 工具（axe-core 4.10.2）
├── Makefile                     # 常用命令入口
└── .github/workflows/ci.yml     # QA → Build → Link check → A11y → Deploy
```

> 说明：`_site/`、`.quarto/`、`_freeze/`（执行缓存）、`book/_book/` 不入库——CI 全量执行源文件，产物随 artifact 部署；本地 freeze 仅作开发加速。不采用多项目子课程结构（`book/` 是例外：它复用 `lectures/` 源的构建子项目，见 §4.1b）。

### 3.2 单项目 Quarto 网站原则

- 根目录唯一 `_quarto.yml`（`project: type: website`，`output-dir: _site`）。
- 站内链接写 `.qmd`（Quarto 自动转换为 `.html`）；指向 PPTX/数据等资源的链接写真实相对路径（如 `../slides/lecture-01-r-and-rstudio.pptx`）。
- `slides/*.qmd` 使用 `format: pptx`，由 `quarto render` 一并渲染到 `_site/slides/*.pptx`（已验证可行，无需单独的 slides 子项目）。
- 站点**自包含**：不引用其他课程站点的相对链接；外部链接使用完整 URL。
- `site-url: https://csu-dbi.github.io/bioinfo-r4ds-2027/`；`repo-url: https://github.com/CSU-DBI/bioinfo-r4ds-2027`。
- 导航：顶部导航栏（首页、课程地图、教学大纲、讲义（按模块下拉）、大作业、指南、资源）+ 讲义页左侧**命名侧栏** `lectures-nav`（`lectures/_metadata.yml` 写 `sidebar: lectures-nav`，避免全局侧栏泄漏到首页等页面；不用 `contents: auto`，否则会把 `slides/` 纳入侧栏）。侧栏/导航由脚本从 `schedule.yml` 生成并做 `--check` 比对，PPTX 下载放页内按钮。启用 Quarto 搜索、深色模式、代码复制。
- `repo-actions: [edit, source]`（不用 `issue`，避免学生在公开 issue 暴露身份）；学生提交物与优秀作品展示规则见 §7。

### 3.3 页面命名规范

| 类型 | 规范 | 示例 |
|---|---|---|
| 讲次文件 | `lecture-XX-<slug>.qmd`（XX 两位数字；slug 小写 ASCII 连字符） | `lecture-01-r-and-rstudio.qmd` |
| 幻灯片 | 与讲次同名，位于 `slides/` | `slides/lecture-01-r-and-rstudio.qmd` |
| 模块页 | `modules/module-0X-<slug>.qmd` | `modules/module-01-foundations.qmd` |
| 数据文件 | 小写下划线 | `data/airway_counts.csv` |
| 图片 | 小写连字符 + 讲次前缀 | `assets/figures/l17-pca-scores.png` |
| 交叉引用标签 | `fig-lXX-…` / `tbl-lXX-…` / `eq-lXX-…` | `#fig-l17-pca-scores` |

### 3.4 讲义 frontmatter 模板

```yaml
---
title: "第 01 讲 · 课程导览、R 环境搭建与向量基础"
subtitle: "从课程地图与环境验收，到 RStudio/Positron、Quarto 与 Git 的第一步"
session: 1
module: 1
syllabus_item: 1
time:
  lecture: 60        # 分钟
  practice: 30       # 分钟（30–50%）
  formal_lab: 0      # 分钟（计入官方 16 实践学时）
deliverable: "可运行的 R 脚本、Quarto 渲染页、本地 Git 提交 + 1 句反思"
lo: [LO1-1, LO1-2, LO1-3, LO1-4]   # 与 docs/design/alignment-matrix.md 对应
keywords: [R, RStudio, Positron, Quarto, Git, vector, reproducible-report]
---
```

`session`、`module`、`syllabus_item`、`time`、`deliverable`、`lo` 必须与 `_data/schedule.yml` 及 `docs/design/alignment-matrix.md` 一致（QA 自动比对；键名以 `schedule.yml` 为唯一来源）。

### 3.5 首页与关键页面

- `index.qmd`：全新设计（不是任何现有课程站点的模板套用）——课程标识与一句话定位、「三步开始」（第 0 讲装环境 → 本周 20′ 预习卡 → 带问题来课堂）、本周/下次截止动态卡、学习预算（课前 20′、课中 90′、课后 ≤2 h；大作业周 6–8 h）、5 个模块学习路径图、32 讲路线图、「90 分钟的课堂怎么上」时间轴、两次大作业说明、教学团队；「下载全部 PPT」降级为次级入口。
- `schedule.qmd`：由 `_data/schedule.yml` 渲染的 32 讲总表（模块、大纲对应、实践占比、讲义/PPTX 链接、当堂交付物）。
- `syllabus.qmd`：官方大纲逐字转写 + 20 条内容↔32 讲映射 + 学时核对（48+16=64）。
- 模块页 ×5：模块目标、对应大纲条目、讲次列表、学完能做什么。
- `guides/setup.qmd`：「第 0 讲 · 环境验收」安装指南（国内镜像 + 云端备用）与 48 小时自检提交入口。

---

## 4. 命令与质量门

### 4.1 常用命令

```bash
make preview            # quarto preview
make nav                # 从 _data/schedule.yml 重新生成讲义侧栏
make render             # 全量构建：网站 + 全部 PPTX → 书籍 HTML/PDF/EPUB → 归档
make render-one FILE=lectures/lecture-01-r-and-rstudio.qmd
make check-static       # 静态 QA：导航同步 + 依赖 + 课程一致性 + 内容契约
make check-build        # 渲染后 QA：_site/PPTX + 书籍产物
make check-a11y         # 可访问性门（先 npm ci 与 pip install -r scripts/requirements-a11y.txt && playwright install chromium）
make check              # check-static + render + check-build
make clean              # 清理 _site 与临时产物
```

### 4.2 QA 脚本（`scripts/`，CI 与本地共用）

| 脚本 | 检查内容 |
|---|---|
| `validate_curriculum.py` | `syllabus.yml` / `schedule.yml` 一致性：32 讲、20 条内容全覆盖且顺序一致、**逐条**比对大纲实践学时 × 45（`formal_lab` 合计 720 分钟）、学时加总（64=48+16）、每讲 `lecture+practice=90`、实践占比 30%–50%（S32 例外标记）、当堂交付物非空；解析 `docs/design/alignment-matrix.md` §3，逐讲镜像核对 LO 编号集合、当堂交付物与考核映射 |
| `validate_content.py` | 逐行正则解析（跳过代码块与 YAML frontmatter，避免代码样例误报；AST 解析未实现，依赖见 `scripts/requirements.txt`）；讲义 frontmatter 与 `schedule.yml` 完全一致（含标题、`syllabus_item`、`formal_lab`、`deliverable`、LO 编号集合）；9 个必备二级标题存在且顺序正确；标题层级不跳级；唯一 `## 核心概念`，其下 `###` 概念数 ≤5，其中 2–3 个含「情境/直觉/定义/示例/边界」五锚点，且与幻灯片 `# 概念 N` 节数一致；≥3 条可测量学习目标（层级动词匹配）；常见误区 ≥3 条且带来源；`## 自测` 3–5 题；`## 延伸阅读` 每条带标签；无 `TODO/TBD/占位`；图片块必须有非空 `#| fig-alt` 与 `#| label: fig-lXX-…`（`fig-alt` 不得与 `fig-cap` 同文）；`eval: false` 须为 `#| eval: false # 原因: …`；引用 key 存在于 `references.bib`（排除 `fig-/tbl-/eq-/sec-` 与邮箱）；实践代码块只读 `data/` 或包内数据；30′ 实践恰为 1 个当堂任务，45′ 任务的计时子步骤之和须等于任务时长；幻灯片只允许继承 `slides/_metadata.yml` 的 `pptx` 模板与尺寸，代码 ≤12 行、每页 ≤5 条要点 |
| `validate_build.py` | 渲染后检查 `_site`：32 个讲义 HTML、32 个 PPTX 存在；PPTX 为合法 zip 且页数 15–28；**内容页备注覆盖率 100%**（除 Title Slide/Section Header）；无残留 `.qmd` href；每页 PPTX 下载链接可达；模块页主内容链接到全部对应讲次；扫描全部 HTML、EPUB（xhtml/opf）与 PDF（URI 注释）中的站内绝对 URL，确认 `_site` 本地目标存在；`TODO/TBD` 扫描覆盖 notes；内部链接交给 lychee，脚本只查本地下载文件 |
| `gen_nav.py` / `check_deps.py` | 侧栏由 `schedule.yml` 生成（`--check` 进 QA）；扫描全部学生材料中的 `library()`/`require()` 与 `pkg::` 调用，与 `DESCRIPTION`（Imports/Depends/LinkingTo/Suggests）对账；讲义/幻灯片/大作业用到的包须列入环境验收预装清单 |
| `check_variants.py` | 校验 A1/A2 变体库：54 个变体 ID/数量/分轨；A1 Track B 仅单预测变量简单回归；Track A 扰动命中模型变量且改变模型样本量；Track C 9 个设计非仅种子重复；A2 Track B 使用含 `functional_class` 的大数据集；Track D 对应 4 篇不同候选；本地数据文件存在 |
| `check_a11y.py` | 可访问性门：Playwright 启动本地 HTTP 服务加载 `_site`，注入 `axe-core`（`package.json` 固定 4.10.2）扫描亮色全部页面与暗色代表页（含全部 `book/` 页面，经 `quartoToggleColorScheme()` 真实切换）；拦截未捕获 JS 错误；`region` 规则因 Quarto 隐藏跳转链接豁免，其余 WCAG 2.1 A/AA 与最佳实践规则违例即失败。依赖 `scripts/requirements-a11y.txt`（Playwright）与 `npm ci` |
| `postrender.py` | post-render：PPTX 页脚注入、校徽图片关系补全、课件 zip 打包、`teaching-slides/` 复制、`_site/llms.txt` 生成 |
| `collect_book.py` / `make_cover.py` | 书籍：Quarto book 原生三格式（HTML 主题 / Typst PDF 自定义模板 / EPUB）归档——HTML 全书 → `_site/book/`，PDF/EPUB → `_site/downloads/r4ds-2027-book.*`；归档 EPUB 时把 `assets/fonts/ttf/` 的 11 个 TTF 子集内嵌进包并补 `@font-face` 与 OPF manifest，`--check` 校验字体数；`make_cover.py` 生成 EPUB 封面 `book/cover.png` |
| `build_reference_pptx.py` / `patch_reference_pptx.py` | 课件母版：校徽 + 色带注入母版 XML；Arial/YaHei 正文、Consolas 代码字体 |

### 4.3 CI/CD（`.github/workflows/ci.yml`）

- **触发**：`pull_request`、`push`（main）、`workflow_dispatch`。
- **jobs**：
  1. `qa-static`：checkout → setup-python（3.13，`cache: pip`，`pip install -r scripts/requirements.txt`）→ `gen_nav.py --check` + `check_deps.py` + `check_variants.py` + `validate_curriculum.py` + `validate_content.py`（快速失败）
  2. `deps`：setup-r（固定 `4.5.2`；CRAN 二进制固定到 PPM 日期快照 `noble/2026-12-31`，升级时同步升缓存 key 的 `-vN`）→ 预装 BiocParallel（钉 Bioconductor 3.24 仓库，其 1.48 为纯 R；3.22 的 1.44.0 带 bundled boost，在 CI 编译器上编译失败）→ `setup-r-dependencies`（依据 `DESCRIPTION` 全量安装，Linux 无 Bioc 二进制、pak 源码编译整棵树需 40–60 分钟）→ 显式 `actions/cache` 持久化 R 库
  3. `render`（needs: qa-static, deps）：恢复 R 库缓存（`setup-r-dependencies` 内部缓存跨 job 不可靠，故改为显式缓存）→ setup-quarto `1.11.10` → 安装中文字体（`fonts-noto-cjk`；随库 TTF 复制到 `~/.local/share/fonts`，逐字族断言后 `fc-cache -f`）→ setup-python → `quarto check knitr` → `make render`（网站 + PPTX + 书籍）→ `make check-build` → 上传 `_site` artifact
  4. `link-check`：下载 `site` artifact 到 `_site`，lychee `--offline --root-dir _site _site` 只查站内链接（必须全部通过）；**外链另设 `schedule` 非阻断 job**（去掉 `--offline`；exclude 以内联 `--exclude` 写在该 workflow 里并逐条注明理由，无单独的 `lychee.toml`）
  5. `a11y`：下载 `site` artifact 到 `_site` → setup-python 3.13 + setup-node 22 → `pip install -r scripts/requirements-a11y.txt`、`playwright install --with-deps chromium`、`npm ci` → `python scripts/check_a11y.py`（亮色全部页面 + 暗色代表页与全部书籍页，阻断）
  6. `deploy`：仅 main 且前序全部通过 → `actions/configure-pages@v6` + `actions/upload-pages-artifact@v5` + `actions/deploy-pages@v5`（job 级 `concurrency: {group: pages, cancel-in-progress: false}`、`environment: github-pages`、`permissions: pages write, id-token write`）
- **runner**：钉 `ubuntu-24.04`（26.04 的 GCC 15 使 BiocParallel 源码编译失败）；第三方 action 以完整 40 位 commit SHA 锁定（短 SHA 不被 GitHub 接受），Dependabot 每周自动升级。
- **Pages**：已通过 API 启用（`build_type=workflow`，一次性设置，无需再手动）。
- **workflow 级 concurrency**：`group: ${{ github.workflow }}-${{ github.ref }}`，`cancel-in-progress: ${{ github.event_name == 'pull_request' }}`（避免 PR 阻塞 main 部署）。
- **质量门**：`qa-static`、`render`、`link-check`、`a11y` 全绿才允许合并；main 分支保护启用必需检查；Pages Source 须在仓库 Settings→Pages 手动设为 GitHub Actions（`configure-pages` 的 `enablement` 需 administration 权限，`GITHUB_TOKEN` 无此权限）。
- **安全**：禁止在 workflow 中写入密钥；只使用 `GITHUB_TOKEN`；不使用 `pull_request_target` 执行 fork 代码；第三方 action 按 commit SHA 固定并启用 Dependabot；PR job 的 checkout 设 `persist-credentials: false`。
- **freeze 约定（2026-12-29 修订）**：`_freeze/` 与 `book/_freeze/` 为本地执行缓存，**不入库**（曾经入库导致两次「冻结漂移」——数据变更后旧结果上线；改由 CI 全量执行源文件消除该类问题）。本地改 `data/` 或 `R/` 后无须手动 unfreeze：缓存自动失效重跑；`make unfreeze FILE=…` 保留用于强制单页重算。

### 4.4 Definition of Done（完成定义）

- [ ] `schedule.yml` 已登记/更新，且与讲义 frontmatter 一致
- [ ] 讲义结构完整（§2.2 九个部分），概念解构到位，示例可运行
- [ ] 课堂实践 ≤ 50% 且 ≥ 30%（S32 例外），有提示、验收标准、自检清单、当堂交付物；完整答案分层（示例/自测可折叠公开，当堂任务仅教师版）
- [ ] 幻灯片 qmd 完成，渲染出的 `.pptx` 页数达标、有讲稿备注、无占位文本
- [ ] 素材/数据/图片有出处与许可记录；引用 key 有效
- [ ] **内容-课时匹配审计**：讲授 45–60′ 内的代码块 ≤ 8 个、核心概念 ≤ 5 个（2–3 个五步）、课堂实践任务数与 practiceMin 匹配（30′ 恰为 1 个当堂任务，可另加 ≤5′ 微实践；45′ ≤3 个；任务内子步骤写作「第 N 步」，不计为独立任务）；讲义正文 ≥3000 字但讲授内容可在一节课讲完——**过载与欠载都是评审问题**；科学准确性与完整性由批次评审（教学法 + 学科）逐讲确认
- [ ] `make check` 与 `make check-a11y` 全部通过；PR 中附验证证据（命令输出/截图）

---

## 5. AI 助手工作流程

1. **开工前**读：本文件 → `_data/schedule.yml` → `docs/design/curriculum-map.md` → 目标讲次已有内容 → `docs/design/repository-plan.md` 相关章节。
2. **先计划后动手**：多文件改动先给出简短计划；遇到规范未覆盖的情况，先问再做。
3. **垂直切片**：一次只完整交付一讲（讲义 → 实践 → 幻灯片 → 链接 → 渲染 → 校验），不要半成品铺开。
4. **用证据说话**：声称完成前必须实际运行 `make check` 并引用输出。不得跳过或伪造检查。
5. **小步提交**：提交信息使用 Conventional Commits（`feat:`、`fix:`、`docs:`、`chore:`、`ci:`）；不提交 `_site/`、`.quarto/`、`.DS_Store`、本地临时文件。
6. **不改无关文件**；删除代码时同步清理残留注释、导入与不可达辅助函数。
7. **不得**：
   - 修改官方大纲文字、学时、顺序，或增删大纲主题
   - 用 revealjs/HTML 幻灯片替代 `.pptx`
   - 把当堂作业改成课后作业
   - 复制粘贴受版权保护的教材正文/图片
   - 编造数据、运行结果、文献或链接
   - 手动编辑 `_site/` 或已生成的 `.pptx`（一次性课堂微调副本除外且不入库）
   - 在构建期联网下载数据

---

## 6. 参考材料与融合方式

| 材料 | 借用什么 | 版权/引用注意 |
|---|---|---|
| *R for Data Science* (2e), Wickham et al.（<https://r4ds.hadley.nz/>） | tidyverse 工作流、数据导入/整理/转换、ggplot2、Quarto、函数与迭代的章节骨架 | 仅借鉴概念与章节组织；不翻译、不复制、不改写/改编原书正文与示例（CC BY-NC-ND）；示例独立编写并引用章节 |
| *Data Analysis for the Life Sciences* / PH525x, Irizarry & Love（<https://leanpub.com/dataanalysisforthelifesciences>） | 生物医学统计案例、推断/多重检验/线性模型/批次/降维/聚类/机器学习的生信叙事与数据集 | 在线版 MIT License（基因组学课程页标注），印刷版 CRC Press 2017；仅引用来源，数据集注明出处与许可 |
| *Modern Statistics for Modern Biology*, Holmes & Huber（<https://www.huber.embl.de/msmb/>） | 现代统计视角：距离、聚类、PCA、高维数据、模拟与稳健统计 | CC BY-NC-SA 4.0；仅引用来源 |
| *The RBioc Book*, Davis & Shepherd Kern（<https://seandavi.github.io/RBiocBook/>，版本 2026.08.06，DOI 10.5281/zenodo.20574829） | Bioconductor 对象（SummarizedExperiment、GRanges）、GEOquery、Quarto book 工程实践（freeze、llms.txt）、以「图式（schema）」组织概念 | CC BY 4.0：可署名改写复用，仍须记录出处 |
| *R for Bio Data Science*, DTU 22100/22160（<https://r4bds.github.io/>） | 课程元素：Lab/Primer/Guide 的分层、分组作业、项目与 AI 使用声明（Declaration of AI Use） | 仅借鉴结构，不复制内容（CC BY-NC-ND） |
| `WangLabCSU/courses`（参考仓库） | 院系品牌标识（校徽、教师信息规范）、部署经验、链接陷阱（`.html` vs `.qmd`） | 同一维护者；本站重新设计，不复用其多项目结构 |
| 2026 年旧版备课材料（本地归档，不入库） | 32 讲选题顺序、作业/考试草稿、既往评审教训（首讲过载、管道不统一、数据兜底） | 仅作内部参考，重新编写；不得直接照搬 |
| OpenAI/Quarto/Bioconductor 官方文档 | Quarto、PPTX、包文档的事实依据 | 链接引用 |

---

## 7. 版权与许可

- 分层许可：**文字、讲义、幻灯片、网站设计与图** = CC BY-NC-SA 4.0；**代码（R 代码块、Python 脚本、模板、`data-raw/`）** = MIT；`license.qmd` 须写明分层。
- 第三方素材：仅使用开放许可（CC-BY/CC0/公有领域）或原创；在 `assets/figures/CREDITS.md` 与 `data/README.md` 记录来源、作者、许可与链接；未核实许可一律标「待核实」。
- 校徽、教师照片等院系标识不纳入 CC 许可，使用前须取得授权。
- 学生提交物（作业、AI 声明、同伴互评记录）不进公开仓库；展示优秀作品须书面同意并去标识；公开页面不出现学生姓名、学号、成绩。
- 本项目**不是**任何第三方教材的衍生译本；引用一律以 `references.bib` 形式标注。

---

## 8. 联系与变更

- 维护者：王诗翔（wangshx@csu.edu.cn），中南大学 · 生物医学信息系（Department of Biomedical Informatics, Central South University）
- 实验室：<https://wanglabcsu.github.io/>｜GitHub 组织：<https://github.com/CSU-DBI>
- 本文件变更须同步更新 `docs/design/repository-plan.md` 与版本日期；重大决策记入 `docs/design/evaluation-report.md` 的「决策记录」。

*最后更新：2027-01-02*
