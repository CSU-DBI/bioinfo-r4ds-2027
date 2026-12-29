# 数据预处理脚本：data/diag_sick.csv
# 用途：S15 课堂实践——「有病」的回归数据集（方差随 x 增大 + 1 个高杠杆高影响点，待诊断与修正）
# 真实结构：y = 3 + 0.8x + (1 + 0.25x)*eps；x[7]=10 处 y 人为偏离 −10
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_diag_sick.R（在仓库根目录）

set.seed(2027)
n <- 40
x <- runif(n, 1, 10)
x[7] <- 10
y <- 3 + 0.8 * x + (1 + 0.2 * x) * rnorm(n, 0, 0.8)
y[7] <- y[7] - 6           # 高杠杆 + 高影响点
df <- data.frame(
  sample_id = sprintf("D%02d", 1:n),
  dose = round(x, 2),
  response = round(y, 2)
)
dir.create("data", showWarnings = FALSE)
write.csv(df, "data/diag_sick.csv", row.names = FALSE)
