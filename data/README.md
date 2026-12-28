# 教学数据集登记（构建期不联网；所有数据本地化，来源与许可逐条登记）

| 文件 | 用途（讲次） | 来源 | 许可 | 获取/生成日期 | 预处理脚本 |
|---|---|---|---|---|---|
| `sample_info.csv` | S02：数据框子集、向量化函数、第一份 Quarto 报告 | 合成数据（命名风格仿 airway colData） | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-28 | `data-raw/make_sample_info.R` |
| `gene_expression.csv` | S01：向量、索引与 NA 的课堂实践 | 合成数据（基因 ID/符号沿用人类参考基因惯用示例，数值为教学设定） | 随课程内容 CC BY-NC-SA 4.0 | 2026-12-28 | `data-raw/make_gene_expression.R` |

## 登记规则（AGENTS.md §2.5）

- 新数据入库前必须在此登记：来源、许可、URL、获取日期、预处理脚本。
- 预处理脚本放 `data-raw/`，可重跑生成 `data/` 下同名文件。
- 涉及真实数据集（如 Bioconductor 数据包）时，许可以包 DESCRIPTION 为准，未核实前标「待核实」。
