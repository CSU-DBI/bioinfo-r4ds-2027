# 数据预处理脚本：data/confounding_demo.csv
# 用途：S14 课堂实践——混杂调整与交互作用（n=60；真实模型含 sex×treatment 交互）
# 结构：sbp_drop = 2*treatment + 0.15*(age-50) + 3*interaction(sex=female&treatment) + 噪声
#       且 treatment 分配与 age 相关（轻度混杂：年轻者更易入处理组）
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_confounding_demo.R（在仓库根目录）

set.seed(2027)
n <- 60
age <- round(rnorm(n, 50, 9))
# 轻度混杂：处理入组概率随年龄降低
treatment <- rbinom(n, 1, plogis(0.4 - 0.03 * (age - 50)))
sex <- rbinom(n, 1, 0.5)   # 1 = female
sbp_drop <- round(
  2 * treatment + 0.15 * (age - 50) + 3 * treatment * sex + rnorm(n, 0, 2.5), 1)
df <- data.frame(
  subject_id = sprintf("C%02d", 1:n),
  age = age,
  sex = ifelse(sex == 1, "female", "male"),
  treatment = ifelse(treatment == 1, "drug", "placebo"),
  sbp_drop = sbp_drop
)
dir.create("data", showWarnings = FALSE)
write.csv(df, "data/confounding_demo.csv", row.names = FALSE)
