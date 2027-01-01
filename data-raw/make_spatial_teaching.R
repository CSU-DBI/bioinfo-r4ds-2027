# 生成空间转录组模拟教学数据（S32）
# 说明：规则 12×12 网格上模拟 144 个 spot、4 种组织区域，用于空间邻域与整合分析练习；
# 数据为模拟，不代表真实组织样本。
set.seed(20270302)

gx <- rep(1:12, times = 12)
gy <- rep(1:12, each = 12)
spot_id <- sprintf("spot_%03d", seq_len(144))
coords <- data.frame(spot_id = spot_id, x = gx, y = gy)

# 中心为肿瘤核心，边缘为基质，两者之间为浸润边缘，右上角为免疫龛
radius <- sqrt((gx - 6.5)^2 + (gy - 6.5)^2)
region <- ifelse(radius <= 2.4, "Tumor_core",
          ifelse(radius <= 4.2, "Invasive_margin",
          ifelse(gx >= 8 & gy >= 8, "Immune_niche", "Stroma")))
region <- factor(region, levels = c("Tumor_core", "Invasive_margin", "Stroma", "Immune_niche"))
coords$region_reference <- as.character(region)

gene_sets <- list(
  Tumor_core = c("EPCAM", "KRT8", "KRT18", "KRT19", "MKI67", "TOP2A", "SOX4"),
  Immune = c("PTPRC", "CD3D", "CD3E", "CD8A", "MS4A1", "CD79A", "LYZ", "NKG7"),
  Stroma = c("COL1A1", "COL1A2", "COL3A1", "FAP", "ACTA2", "DCN", "LUM")
)
genes <- c(unlist(gene_sets), c("ACTB", "GAPDH", "B2M", "RPL13A", "MALAT1"))
genes <- unique(genes)
counts <- matrix(0L, nrow = length(genes), ncol = nrow(coords),
                 dimnames = list(genes, spot_id))

set.seed(20270302)
spot_lib <- round(runif(nrow(coords), 1800, 4200))
for (j in seq_len(nrow(coords))) {
  eta <- rep(log(1.0 * spot_lib[j] / 1000), length(genes)); names(eta) <- genes
  eta[gene_sets$Tumor_core] <- eta[gene_sets$Tumor_core] + log(1.2 + 25 * (region[j] == "Tumor_core"))
  eta[gene_sets$Immune] <- eta[gene_sets$Immune] + log(1.2 + 22 * (region[j] == "Immune_niche") + 6 * (region[j] == "Invasive_margin"))
  eta[gene_sets$Stroma] <- eta[gene_sets$Stroma] + log(1.2 + 20 * (region[j] == "Stroma") + 5 * (region[j] == "Invasive_margin"))
  eta[c("ACTB", "GAPDH", "B2M", "RPL13A", "MALAT1")] <- eta[c("ACTB", "GAPDH", "B2M", "RPL13A", "MALAT1")] + log(120)
  counts[, j] <- rnbinom(length(genes), mu = exp(eta), size = 2.5)
}

out_counts <- data.frame(gene = genes, counts, check.names = FALSE)
write.csv(out_counts, "data/spatial_counts.csv", row.names = FALSE)
write.csv(coords, "data/spatial_spot_metadata.csv", row.names = FALSE)

cat("spatial teaching data:", nrow(counts), "genes x", ncol(counts), "spots\n")
cat("regions:\n"); print(table(region))
