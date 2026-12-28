# 数据预处理脚本：data/vitals_wide.csv
# 用途：S04 课堂实践（pivot 长宽转换 + ggplot2）——6 名受试者两周随访血压（宽表）
# 数据为教学合成；无真实受试者信息
# 运行：Rscript data-raw/make_vitals_wide.R（在仓库根目录）

df <- data.frame(
  patient = paste0("PT", 1:6),
  sbp_week0 = c(128, 132, 118, 145, 137, 126),
  sbp_week4 = c(122, 129, 120, 138, 127, 125),
  dbp_week0 = c(82, 85, 78, 94, 88, 80),
  dbp_week4 = c(78, 82, 77, 88, 83, 79)
)

dir.create("data", showWarnings = FALSE)
write.csv(df, "data/vitals_wide.csv", row.names = FALSE, na = "")
