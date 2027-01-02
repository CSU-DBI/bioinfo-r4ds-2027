# 教学数据集登记（构建期不联网；所有数据本地化，来源与许可逐条登记）

| 文件 | 用途（讲次） | 来源 | 许可 | 获取/生成日期 | 预处理脚本 |
|---|---|---|---|---|---|
| `sample_info.csv` | S02：数据框子集、向量化函数、完整 Quarto 报告 | 合成数据（命名风格仿 airway colData） | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-28 | `data-raw/make_sample_info.R` |
| `pheno_raw.csv` | S03：数据导入与 dplyr 清洗（含缺失、异常、不一致类别） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-28 | `data-raw/make_pheno_raw.R` |
| `pheno_clean.csv` | S04 起复用的 S03 清洗快照（口径见脚本注释） | 由 `pheno_raw.csv` 清洗生成 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-28 | `data-raw/make_pheno_clean.R` |
| `vitals_wide.csv` | S04：pivot 长宽转换 + ggplot2 图形语法 | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-28 | `data-raw/make_vitals_wide.R` |
| `gene_expression.csv` | S01：向量、索引与 NA 的课堂实践 | 合成数据（基因 ID/符号沿用人类参考基因惯用示例，数值为教学设定） | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-28 | `data-raw/make_gene_expression.R` |
| `drug_trial.csv` / `pain_paired.csv` | S09 讲义示例：独立两样本与配对设计的 t/Wilcoxon 检验 | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_trial_data.R` |
| `drug_trial_practice.csv` / `pain_paired_practice.csv` | S09 当堂任务：与示例同构、参数与种子不同的变体（24 人两独立组 + 12 人配对） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2027-01-01 | `data-raw/make_trial_data.R` |
| `expression_age.csv` | S13：简单线性回归（表达量 ~ 年龄） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_expression_age.R` |
| `confounding_demo.csv` | S14：混杂调整、哑变量、交互与 VIF（真实模型含 sex×treatment 交互 + 轻度年龄混杂） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_confounding_demo.R` |
| `diag_sick.csv` | S15：模型诊断教学集（异方差 + 右偏 + 高影响点，真值已知） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_diag_sick.R` |
| `expr_distance.csv` | S16：距离与标准化对比（20 样本×6 基因，隐藏亚型 A/B，尺度悬殊） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_expr_distance.R` |
| `rnaseq_pca_qc.csv` | S17：PCA 质控（PC1=批次、PC2=条件、QC23 离群，真值已知） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_pca_qc.R` |
| `deg_limma.csv` | S24 结果官方快照（S27 富集分析的输入；~cell+dex，BH 校正） | 由 airway 经 limma-voom 生成 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_deg_limma.R` |
| `chip_peaks.csv` / `gene_model.csv` | S26：GRanges 区间运算与 peak 注释（合成 1-based 坐标，含 chrM/星号链/远端 peak） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_granges_teaching.R` |
| `chip_peaks_a2.csv` / `gene_model_a2.csv` | A2 Track B：区间分配、距离阈值敏感性与按 `functional_class` 的分类富集（240 基因 × 90 峰，4 条染色体，含 5–50kb 基因沙漠峰） | 合成教学数据（`set.seed(20270401)` 生成；非真实实验测量） | 随课程内容 CC BY-NC-SA 4.0 | 2027-01-02 | `data-raw/make_granges_a2.R` |
| `omics_ml.csv` | S30：端到端组学分类（80 样本×30 特征，3 信号基因+27 噪声） | 合成数据 | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-29 | `data-raw/make_omics_ml.R` |
| `tcga_laml.maf.gz` | S26：突变类型、MAF 字段、maftools 汇总；S28：突变状态与生存关联；A2 Track C 扩展分析数据 | TCGA-LAML 急性髓系白血病队列公开 MAF（193 样本，1732 条变异记录）；原始研究见 TCGA 2013（`references.bib`）；转存自课程负责人旧课程仓库 `WangLabCSU/courses`，同时随 `maftools` 2.26.0 的 `extdata` 分发 | TCGA 公开数据（open-access）；再分发条款以 TCGA/NCI 数据使用政策为准；本仓库仅作教学使用 | 2027-01-01 | 原样转存（取数脚本见 `data-raw/prepare_laml_data.R` 注释） |
| `tcga_laml_clinical.tsv` | S28：生存分析原始临床表（200 条记录，含 12 条随访天数非有限值） | TCGA-LAML 临床摘录；转存自课程负责人旧课程仓库 `WangLabCSU/courses` | TCGA 公开数据（open-access） | 2027-01-01 | `data-raw/prepare_laml_data.R` |
| `laml_clinical_clean.csv` | S28：清洗后的 188 条可分析临床记录（`Tumor_Sample_Barcode`、`FAB_classification`、`survival_days`、`overall_survival`） | 由 `tcga_laml_clinical.tsv` 清洗派生 | 随课程内容 CC BY-NC-SA 4.0（派生表） | 2027-01-01 | `data-raw/prepare_laml_data.R` |
| `laml_mutation_status.csv` | S28：199 个样本 × 7 个 AML 驱动基因的 mutated/wildtype 状态宽表（由 MAF 派生） | 由 `tcga_laml.maf.gz` 与临床样本清单派生 | 随课程内容 CC BY-NC-SA 4.0（派生表） | 2027-01-01 | `data-raw/prepare_laml_data.R` |
| `sc_counts.csv` / `sc_cell_metadata.csv` | S31：单细胞转录组 QC、标准化、PCA、聚类与标志基因注释（38 基因 × 240 细胞；4 类免疫细胞各 60 个，含 6 个低质量细胞；4 名供者、2 个批次） | **模拟教学数据**（`set.seed(20270301)` 生成；非真实患者/样本测量，不可用于生物学结论） | 随课程内容 CC BY-NC-SA 4.0 | 2027-01-01 | `data-raw/make_scrna_teaching.R` |
| `spatial_counts.csv` / `spatial_spot_metadata.csv` | S32：空间转录组 spot 区域、邻域与细胞类型整合（27 基因 × 144 spot，12×12 网格；4 种区域） | **模拟教学数据**（`set.seed(20270302)` 生成；非真实组织测量，不可用于生物学结论） | 随课程内容 CC BY-NC-SA 4.0 | 2027-01-01 | `data-raw/make_spatial_teaching.R` |

## 登记规则（AGENTS.md §2.5）

- 新数据入库前必须在此登记：来源、许可、URL、获取日期、预处理脚本。
- 预处理脚本放 `data-raw/`，可重跑生成 `data/` 下同名文件。
- 涉及真实数据集（如 Bioconductor 数据包、TCGA 公开数据）时，许可以包 DESCRIPTION 与数据提供方政策为准，未核实前标「待核实」。
- 模拟教学数据在讲义、幻灯片与图书中须注明「模拟数据」，不得解读为真实生物学发现。
