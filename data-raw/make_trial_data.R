# 数据预处理脚本：data/drug_trial.csv + data/pain_paired.csv
#          以及 S09 当堂任务变体 data/drug_trial_practice.csv + data/pain_paired_practice.csv
# 用途：S09 课堂实践——独立两样本（药物 vs 安慰剂）与配对设计（服药前/后）
#      前两组供讲义示例，后两组供当堂任务：结构相同、参数与种子不同
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_trial_data.R（在仓库根目录）

set.seed(2027)

# 独立两样本：SBP 降幅（mmHg）；处理组效应 +5，偏态尾（1 个异常响应者）
ctrl <- round(rnorm(12, 1.2, 2.5), 1)
drug <- round(c(rnorm(11, 6.0, 2.8), 16.4), 1)
trial <- data.frame(
  subject_id = sprintf("S%02d", 1:24),
  arm = rep(c("placebo", "drug"), each = 12),
  sbp_drop = c(ctrl, drug)
)

# 配对样本：12 名患者服药前后疼痛评分（0-10）；效应约 -1.8
before <- round(rnorm(12, 6.5, 1.2), 0)
after <- pmin(10, pmax(0, round(before - 1.8 + rnorm(12, 0, 0.9), 0)))
paired <- data.frame(
  patient_id = sprintf("P%02d", 1:12),
  pain_before = before,
  pain_after = after
)

dir.create("data", showWarnings = FALSE)
write.csv(trial, "data/drug_trial.csv", row.names = FALSE)
write.csv(paired, "data/pain_paired.csv", row.names = FALSE)

# ---- 当堂任务变体：与讲义示例同构，参数、种子与离群值不同 ----
# 独立两样本：处理组效应更小（+3 左右），1 个 13.8 mmHg 的异常响应者，其余均低于 10
set.seed(2031)
ctrl_b <- round(rnorm(12, 2.0, 2.2), 1)
drug_b <- round(c(rnorm(11, 5.2, 2.5), 13.8), 1)
trial_b <- data.frame(
  subject_id = sprintf("S%02d", 1:24),
  arm = rep(c("placebo", "drug"), each = 12),
  sbp_drop = c(ctrl_b, drug_b)
)

# 配对样本：12 名患者服药前后疼痛评分（0-10）；效应约 -2.3
set.seed(2095)
before_b <- round(rnorm(12, 5.8, 1.4), 0)
after_b <- pmin(10, pmax(0, round(before_b - 2.3 + rnorm(12, 0, 1.0), 0)))
paired_b <- data.frame(
  patient_id = sprintf("P%02d", 1:12),
  pain_before = before_b,
  pain_after = after_b
)

write.csv(trial_b, "data/drug_trial_practice.csv", row.names = FALSE)
write.csv(paired_b, "data/pain_paired_practice.csv", row.names = FALSE)
