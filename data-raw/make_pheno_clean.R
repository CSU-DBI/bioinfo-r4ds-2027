# 数据预处理脚本：data/pheno_clean.csv
# 用途：S03 清洗结果的官方快照（S04 及后续讲次读取）；清洗口径与 S03 讲义一致：
#   Smoking 去空格+小写；BMI>60 标记 bmi_flag 后置 NA；其余缺失保留并在汇总中报告
# 运行：Rscript data-raw/make_pheno_clean.R（在仓库根目录）

pheno <- readr::read_csv("data/pheno_raw.csv", show_col_types = FALSE)
pheno$Smoking <- trimws(tolower(pheno$Smoking))
pheno$bmi_flag <- !is.na(pheno$BMI) & pheno$BMI > 60
pheno$BMI[pheno$bmi_flag] <- NA

dir.create("data", showWarnings = FALSE)
write.csv(pheno, "data/pheno_clean.csv", row.names = FALSE, na = "NA")
