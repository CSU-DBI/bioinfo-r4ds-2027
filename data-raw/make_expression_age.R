# 数据预处理脚本：data/expression_age.csv
# 用途：S13 课堂实践——40 个样本的单基因表达量与年龄（含真实感噪声）
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_expression_age.R（在仓库根目录）

set.seed(2027)
n <- 40
age <- sample(30:70, n, replace = TRUE)
expr <- round(2.0 + 0.03 * age + rnorm(n, 0, 0.35), 3)   # 真实斜率 0.03/岁
df <- data.frame(
  sample_id = sprintf("A%02d", 1:n),
  age = age,
  gene_expr = expr
)
dir.create("data", showWarnings = FALSE)
write.csv(df, "data/expression_age.csv", row.names = FALSE)
