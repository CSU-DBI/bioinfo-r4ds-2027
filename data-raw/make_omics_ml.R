# 数据预处理脚本：data/omics_ml.csv
# 用途：S30 课堂实践——端到端组学分类（80 样本 × 30 基因；信号弱 + 噪声强，
#       真实结构：3 个信号基因效应 0.8/0.6/0.5 + 27 个纯噪声基因）
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_omics_ml.R（在仓库根目录）

set.seed(2027)
n <- 80
label <- factor(rep(c("case", "control"), each = n / 2))
g1 <- rnorm(n, 0.8 * (label == "case"), 1)
g2 <- rnorm(n, 0.6 * (label == "case"), 1)
g3 <- rnorm(n, 0.5 * (label == "case"), 1)
noise <- matrix(rnorm(n * 27), nrow = n)
df <- data.frame(gene1 = g1, gene2 = g2, gene3 = g3, noise)
names(df)[4:30] <- paste0("noise", 1:27)
df$label <- label
dir.create("data", showWarnings = FALSE)
write.csv(df, "data/omics_ml.csv", row.names = FALSE)
