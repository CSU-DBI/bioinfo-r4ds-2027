# 数据预处理脚本：data/pheno_raw.csv
# 用途：S03 课堂实践（数据导入与 dplyr）——24 名受试者的临床表型表（含缺失与异常，待清洗）
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_pheno_raw.R（在仓库根目录）

set.seed(2027)

n <- 24
groups <- rep(c("control", "treatment"), each = n / 2)
make_col <- function(mean, sd, round_digits = 1) {
  round(rnorm(n, mean, sd), round_digits)
}

pheno <- data.frame(
  SampleID = paste0("P", sprintf("%02d", 1:n)),
  Group = groups,
  Age = make_col(45, 8, 0),
  BMI = round(c(rnorm(n - 1, 24, 3), 96.7), 1),          # 1 个录入异常值
  HbA1c = make_col(5.6, 0.5, 1),
  SBP = make_col(122, 10, 0),
  Smoking = sample(c("never", "former", "current"), n, replace = TRUE, prob = c(0.6, 0.25, 0.15))
)

# 人为制造缺失：HbA1c 3 个、Age 1 个、Smoking 2 个（不同缺失模式）
pheno$HbA1c[c(3, 9, 17)] <- NA
pheno$Age[21] <- NA
pheno$Smoking[c(5, 12)] <- NA
# 人为制造不一致类别写法
pheno$Smoking[pheno$Smoking == "current"] <- "current "   # 尾随空格（真实的脏数据形态）

dir.create("data", showWarnings = FALSE)
write.csv(pheno, "data/pheno_raw.csv", row.names = FALSE, na = "")
