# 图片与素材出处（assets/figures）

本目录存放讲义与课件引用的静态图片，主要是原创概念图/机制图（SVG）。

## 原创图

以下文件由课程团队原创绘制（含 AI 辅助），与讲义文字一并按 CC BY-NC-SA 4.0 授权：

| 文件 | 用于 | 说明 |
|---|---|---|
| `l01-vector-indexing.svg` | S01 概念二 | 6 元素向量的位置、负、逻辑索引与 NA 传播示意（原创） |
| `l02-df-indexing.svg` | S02 概念一 | 数据框三种取法及其返回类型：`df["lib_size"]` 仍是数据框，`df[["lib_size"]]` 与 `df$lib_size` 是 integer 向量，逻辑行筛选返回数据框（原创） |
| `l03-clean-pipeline.svg` | S03 概念二/概念五 | 24 人表型表的四步清洗管道（读入检查 → 规整标记 → 分组汇总 → 保存快照）与三条缺失策略（删除、插补、视为信息）的代价对比（原创） |
| `l04-grammar-of-graphics.svg` | S04 概念二 | ggplot2 图形语法五层（data、mapping、geom、scale、facet）与 BMI 分组直方图真实计数的对应示意（原创） |
| `l05-robust-shift.svg` | S05 概念二 | 一个 96.7 对四个统计量的影响：均值 5.40→14.53、SD 0.43→28.87 被拉动，中位数 5.20→5.25、MAD 0.15→0.37 几乎不动（原创） |
| `l06-distribution-language.svg` | S06 概念一/概念二 | 离散 B(24, 0.2) PMF 与连续 N(170, 8²) 密度对比（P(X > 178) = 0.159），及按三问选二项/Poisson/正态与负二项边界的概念图（原创） |

| `l07-clt-sampling.svg` | S07 概念一 | 中心极限定理示意：右偏总体反复抽样后样本均值分布趋近钟形，标注 SE = σ/√n 与独立、方差有限、n 够大三个条件（原创） |

## 外部素材

（暂无。使用外部图片前必须核实许可为 CC0 / CC BY / 公有领域，并在此登记：文件、作者、来源 URL、许可、获取日期。规则见 `AGENTS.md` §7 与 `docs/design/content-rebuild.md` §2.9。不得使用版权保留的图片，例如 <https://book.bioinfo.info/> 的图。）
