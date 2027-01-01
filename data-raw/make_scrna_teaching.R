# 生成单细胞转录组模拟教学数据（S31）
# 说明：模拟 PBMC 风格的 4 类免疫细胞，用于 QC、标准化、PCA、聚类与 marker 注释练习；
# 不含真实受试者信息，不作为任何真实生物学结论的证据。
set.seed(20270301)

cell_types <- c("T_cell", "B_cell", "Monocyte", "NK_cell")
markers <- list(
  T_cell   = c("CD3D", "CD3E", "CD8A", "IL7R", "GZMK", "CD2"),
  B_cell   = c("MS4A1", "CD79A", "CD19", "CD79B", "CD74", "HLA-DRA"),
  Monocyte = c("LYZ", "S100A8", "S100A9", "CD14", "FCGR3A", "CST3"),
  NK_cell  = c("NKG7", "GNLY", "KLRD1", "PRF1", "GZMB", "NCAM1")
)
housekeeping <- c("ACTB", "GAPDH", "B2M", "RPL13A", "RPS18", "TMSB4X", "FTL", "FTH1", "MALAT1", "EEF1A1")
mito <- c("MT-CO1", "MT-ND2", "MT-CYB", "MT-ATP6")
genes <- c(unlist(markers), housekeeping, mito)
stopifnot(!anyDuplicated(genes))

n_per_type <- 60
n_cells <- n_per_type * length(cell_types)
cell_type <- rep(cell_types, each = n_per_type)
cell_id <- sprintf("cell_%03d", seq_len(n_cells))
donor <- sample(sprintf("D%d", 1:4), n_cells, replace = TRUE)
batch <- ifelse(donor %in% c("D1", "D2"), "batch1", "batch2")

# 每个细胞的基础文库大小（log-normal）与类型特异的 marker 表达倍数
lib_size <- round(exp(rnorm(n_cells, log(3200), 0.45)))
base_rate <- 0.08
counts <- matrix(0L, nrow = length(genes), ncol = n_cells,
                 dimnames = list(genes, cell_id))

for (j in seq_len(n_cells)) {
  eta <- rep(log(base_rate * lib_size[j] / 1000), length(genes))
  names(eta) <- genes
  mk <- markers[[cell_type[j]]]
  eta[mk] <- eta[mk] + log(runif(length(mk), 35, 70))
  eta[housekeeping] <- eta[housekeeping] + log(160)
  eta[mito] <- eta[mito] + log(runif(1, 0.7, 1.1))
  mu <- exp(eta)
  # 负二项抽样（size=2 引入过度离散）
  counts[, j] <- rnbinom(length(genes), mu = mu, size = 2)
}

# 注入 6 个低质量细胞：线粒体占比高、总计数偏低（供 QC 练习识别）
low_q <- sample(which(cell_type == "T_cell" | cell_type == "Monocyte"), 6)
for (j in low_q) {
  counts[mito, j] <- counts[mito, j] + rpois(length(mito), lambda = 180)
  counts[setdiff(genes, mito), j] <- round(counts[setdiff(genes, mito), j] * 0.35)
}

out_counts <- data.frame(gene = genes, counts, check.names = FALSE)
write.csv(out_counts, "data/sc_counts.csv", row.names = FALSE)

meta <- data.frame(
  cell_id = cell_id,
  donor = donor,
  batch = batch,
  cell_type_reference = cell_type,
  stringsAsFactors = FALSE
)
write.csv(meta, "data/sc_cell_metadata.csv", row.names = FALSE)

cat("scRNA teaching data:", nrow(counts), "genes x", ncol(counts), "cells\n")
cat("median library size:", median(colSums(counts)), "\n")
cat("zero fraction:", round(mean(counts == 0), 3), "\n")
