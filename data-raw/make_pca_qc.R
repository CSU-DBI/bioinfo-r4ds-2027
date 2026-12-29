# 数据预处理脚本：data/rnaseq_pca_qc.csv
# 用途：S17 课堂实践——PCA 质控（24 样本 × 8 基因；真实结构：
#       PC1 由处理批次驱动、PC2 由生物学条件驱动、S23 为离群样本）
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_pca_qc.R（在仓库根目录）

set.seed(2027)
n <- 24
batch <- rep(c("batch1", "batch2"), each = n / 2)      # PC1 方向
condition <- rep(c("control", "treated"), n / 2)       # PC2 方向
genes <- matrix(rnorm(n * 8, 10, 1), nrow = n)
genes[, 1:4] <- genes[, 1:4] + ifelse(batch == "batch2", 2, 0)     # 批次效应
genes[, 5:8] <- genes[, 5:8] + ifelse(condition == "treated", 1.5, 0)  # 生物学效应
genes[23, ] <- genes[23, ] + c(6, -5, 6, -5, 0, 0, 0, 0)           # 离群样本
df <- data.frame(
  sample_id = sprintf("QC%02d", 1:n),
  batch = batch, condition = condition,
  round(genes, 2)
)
names(df)[4:11] <- paste0("gene", 1:8)
dir.create("data", showWarnings = FALSE)
write.csv(df, "data/rnaseq_pca_qc.csv", row.names = FALSE)
