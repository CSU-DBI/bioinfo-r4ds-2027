# 数据预处理脚本：data/deg_limma.csv
# 用途：S24 全链路结果官方快照（S27 富集分析输入）；流程与 S24 讲义一致：
#   CPM>1 至少 2 样本过滤 → TMM → voom(~cell+dex, dex 参考 untrt) → eBayes → topTable 全表
# 运行：Rscript data-raw/make_deg_limma.R（在仓库根目录）

suppressPackageStartupMessages({
  library(airway); library(edgeR); library(limma)
})
data(airway)
cts <- assay(airway)
keep <- rowSums(cpm(cts) > 1) >= 2
y <- DGEList(counts = cts[keep, ])
y <- calcNormFactors(y, method = "TMM")
cd <- as.data.frame(colData(airway))
cd$dex <- factor(cd$dex, levels = c("untrt", "trt"))
X <- model.matrix(~ cell + dex, data = cd)
v <- voom(y, X, plot = FALSE)
fit <- eBayes(lmFit(v, X))
tt <- topTable(fit, coef = "dextrt", number = Inf)
dir.create("data", showWarnings = FALSE)
write.csv(tt, "data/deg_limma.csv", row.names = TRUE, na = "")
