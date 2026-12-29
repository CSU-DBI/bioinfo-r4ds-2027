# 数据预处理脚本：data/chip_peaks.csv + data/gene_model.csv
# 用途：S26 课堂实践——GRanges 区间运算与 peak 注释（合成坐标，避免重注释包依赖；
#       生产场景改用 TxDb/org.Hs.eg.db，S27 演示）
# 坐标为 1-based closed（GRanges 惯例）；基因模型含一条 chain 方向差异
# 运行：Rscript data-raw/make_granges_teaching.R（在仓库根目录）

set.seed(2027)
peaks <- data.frame(
  peak_id = sprintf("peak%02d", 1:10),
  seqnames = c("chr1", "chr1", "chr1", "chr2", "chr2", "chr2",
               "chr3", "chr3", "chrM", "chr9"),
  start = c(1000, 5000, 9000, 2000, 6500, 12000, 3000, 8000, 500, 15000),
  width = c(250, 300, 200, 400, 250, 300, 350, 200, 100, 280),
  strand = c("+", "+", "-", "*", "-", "+", "-", "+", "*", "-"),
  score = round(runif(10, 50, 900))
)

genes <- data.frame(
  gene_id = sprintf("G%02d", 1:12),
  seqnames = c("chr1", "chr1", "chr1", "chr2", "chr2", "chr3",
               "chr3", "chrM", "chr9", "chr1", "chr2", "chr9"),
  start = c(800, 4800, 15000, 1900, 6400, 2800, 7900, 400, 14800,
            20000, 10000, 20000),
  end = c(1200, 5200, 16000, 2200, 6600, 3200, 8300, 700, 15400,
          21000, 11000, 20500),
  strand = c("+", "-", "-", "-", "+", "-", "+", "*", "-", "+", "-", "-"),
  symbol = c("GENE1", "GENE2", "GENE3", "GENE4", "GENE5", "GENE6",
             "GENE7", "MT-GENE", "GENE9", "GENE10", "GENE11", "GENE12")
)

dir.create("data", showWarnings = FALSE)
write.csv(peaks, "data/chip_peaks.csv", row.names = FALSE)
write.csv(genes, "data/gene_model.csv", row.names = FALSE)
