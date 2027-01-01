# 准备 TCGA-LAML 突变与临床教学数据（S26、S28）
# 来源与说明：
# - data/tcga_laml.maf.gz 与 data/tcga_laml_clinical.tsv 取自课程负责人旧课程仓库
#   WangLabCSU/courses（mutation-analysis/data），MAF 同时随 Bioconductor 包 maftools
#   2.26.0 的 extdata 分发；原始研究为 TCGA-LAML（The Cancer Genome Atlas, 2013）。
# - 本脚本只做清洗与教学用状态表派生，不改写原始 MAF/临床文件。
# - 临床文件中 12 条记录的 days_to_last_followup 非有限值，清洗时剔除；保留 188 条可分析记录。
library(readr)
library(dplyr)

clin <- read_tsv("data/tcga_laml_clinical.tsv", show_col_types = FALSE) |>
  filter(is.finite(days_to_last_followup), days_to_last_followup >= 0) |>
  mutate(
    overall_survival = ifelse(Overall_Survival_Status == 1, "dead", "alive"),
    survival_days = days_to_last_followup
  ) |>
  select(Tumor_Sample_Barcode, FAB_classification, survival_days, overall_survival)
write_csv(clin, "data/laml_clinical_clean.csv")

maf <- read_tsv("data/tcga_laml.maf.gz", show_col_types = FALSE)
genes <- c("NPM1", "FLT3", "DNMT3A", "IDH1", "IDH2", "RUNX1", "TP53")
mat <- maf |>
  filter(Hugo_Symbol %in% genes) |>
  distinct(Tumor_Sample_Barcode, Hugo_Symbol) |>
  mutate(status = "mutated") |>
  tidyr::pivot_wider(names_from = Hugo_Symbol, values_from = status, values_fill = "wildtype")

all_samples <- sort(unique(c(clin$Tumor_Sample_Barcode, maf$Tumor_Sample_Barcode)))
status <- tibble(Tumor_Sample_Barcode = all_samples) |>
  left_join(mat, by = "Tumor_Sample_Barcode") |>
  mutate(across(all_of(genes), ~ tidyr::replace_na(.x, "wildtype"))) |>
  write_csv("data/laml_mutation_status.csv")

cat("cleaned clinical rows:", nrow(clin), "\n")
cat("mutation status samples:", nrow(status), "\n")
print(table(maf$Variant_Classification))
