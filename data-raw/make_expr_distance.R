# 数据预处理脚本：data/expr_distance.csv
# 用途：S16 课堂实践——20 个样本 × 6 个基因的表达矩阵（隐藏两个亚型，供距离/标准化对比）
# 结构：亚型 A（10 样本）基因 1-3 高表达；亚型 B（10 样本）基因 4-6 高表达；
#       基因尺度差异悬殊（gene1 数百、gene6 个位数）→ 标准化效应可检
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_expr_distance.R（在仓库根目录）

set.seed(2027)
n <- 20
subtype <- rep(c("A", "B"), each = 10)
base <- c(300, 220, 150, 8, 5, 3)       # 基因尺度悬殊
m <- sapply(seq_along(base), function(j) {
  is_a <- subtype == "A"
  shift <- ifelse(is_a,
                  ifelse(j <= 3, base[j] * 0.6, base[j]),
                  ifelse(j >= 4, base[j] * 1.8, base[j] * 0.55))
  round(pmax(0, shift + rnorm(n, 0, sqrt(base[j]) * 0.25)), 1)
})
df <- data.frame(sample_id = sprintf("S%02d", 1:n), subtype = subtype, m)
names(df) <- c("sample_id", "subtype", paste0("gene", 1:6))
dir.create("data", showWarnings = FALSE)
write.csv(df, "data/expr_distance.csv", row.names = FALSE)
