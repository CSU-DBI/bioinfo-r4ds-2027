# 数据预处理脚本：data/sample_info.csv
# 用途：S02 课堂实践（数据框子集、向量化函数、Quarto 报告）——10 个 RNA-seq 样本的信息表
# 数据为教学合成（命名风格仿 airway colData）；无真实受试者信息
# 运行：Rscript data-raw/make_sample_info.R（在仓库根目录）

df <- data.frame(
  sample_id = c("SRR1039508", "SRR1039509", "SRR1039512", "SRR1039513",
                "SRR1039516", "SRR1039517", "SRR1039520", "SRR1039521",
                "SRR1039534", "SRR1039535"),
  cell_line = rep(c("N061011", "N052611", "N080611", "N061011", "HGCN"), each = 2),
  treatment = rep(c("control", "dexamethasone"), 5),
  lib_size = c(20637971, 21148458, 21529186, 22435499, 22165081,
               21059374, 20577134, 20457824, 21013417, 22004245),
  rna_quality = c(8.3, 8.1, 8.6, NA, 7.9, 8.4, 8.8, 8.2, NA, 8.5)
)

dir.create("data", showWarnings = FALSE)
write.csv(df, "data/sample_info.csv", row.names = FALSE, na = "")
