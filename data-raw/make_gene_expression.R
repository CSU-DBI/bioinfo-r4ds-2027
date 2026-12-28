# 数据预处理脚本：data/gene_expression.csv
# 用途：S01 课堂实践（向量、索引与 NA）——12 个基因的单样本表达计数
# 数据为教学用途合成（基因 ID 取自 Human 参考基因名惯用示例）；无真实受试者信息
# 运行：Rscript data-raw/make_gene_expression.R（在仓库根目录）

df <- data.frame(
  gene_id = c("ENSG00000000003", "ENSG00000000005", "ENSG00000000419",
              "ENSG00000000457", "ENSG00000000460", "ENSG00000000938",
              "ENSG00000000971", "ENSG00000001084", "ENSG00000001197",
              "ENSG00000001460", "ENSG00000001461", "ENSG00000001561"),
  gene_symbol = c("TSPAN6", "TNMD", "DPM1", "SCYL3", "C1orf112", "FGR",
                  "CFH", "FUCA2", "GCLC", "NFYA", "NFYB", "HSPG2"),
  count = c(617, 0, 319, 85, 271, 296, 897, 61, 184, 442, 37, 612)
)

# 人为置空一个值，用于讲解 NA（read.csv 读回后变为 NA）
df$count[4] <- NA

dir.create("data", showWarnings = FALSE)
write.csv(df, "data/gene_expression.csv", row.names = FALSE, na = "")
