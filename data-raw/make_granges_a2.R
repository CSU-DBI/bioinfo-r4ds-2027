# 数据预处理脚本：data/chip_peaks_a2.csv 与 data/gene_model_a2.csv
# 运行：Rscript data-raw/make_granges_a2.R（在仓库根目录）
# 用途：大作业 2 Track B 的区间注释与分类富集数据。
# 与 S26 课堂小数据同构（peak 表 + gene model 表），规模更大，并带 functional_class 注释列。
# 数据为合成教学数据，不来自真实实验。

set.seed(20270401)

chrom_lengths <- c(chr1 = 600000L, chr2 = 500000L, chr3 = 400000L, chr4 = 300000L)
functional_classes <- c("regulation", "signaling", "chromatin", "metabolism")

# 每个染色体放 60 个基因，基因集中在前 60% 区域，尾部留作基因沙漠以检验距离阈值敏感性。
n_per_chr <- 60L
genes <- do.call(rbind, lapply(names(chrom_lengths), function(chr) {
  len <- unname(chrom_lengths[[chr]])
  region <- floor(len * 0.60)
  slot <- region / n_per_chr
  starts <- floor(seq(2000, region - 4000, length.out = n_per_chr))
  starts <- starts + sample(0:max(0L, as.integer(slot - 3500)), n_per_chr, replace = TRUE)
  widths <- sample(1500:3000, n_per_chr, replace = TRUE)
  ends <- pmin(starts + widths - 1L, region)
  data.frame(
    seqnames = chr,
    start = starts,
    end = ends,
    strand = sample(c("+", "-"), n_per_chr, replace = TRUE),
    stringsAsFactors = FALSE
  )
}))

genes$gene_id <- sprintf("G%03d", seq_len(nrow(genes)))
genes$symbol <- sprintf("GENE%03d", seq_len(nrow(genes)))
genes$functional_class <- rep(rep(functional_classes, length.out = n_per_chr), times = length(chrom_lengths))
genes$functional_class <- genes$functional_class[sample(nrow(genes))]
genes <- genes[, c("gene_id", "seqnames", "start", "end", "strand", "symbol", "functional_class")]
rownames(genes) <- NULL

tss <- ifelse(genes$strand == "+", genes$start, genes$end)

make_peak <- function(id, chr, start, width, strand, score) {
  data.frame(peak_id = id, seqnames = chr, start = as.integer(start), width = as.integer(width),
             strand = strand, score = as.integer(score), stringsAsFactors = FALSE)
}

peak_rows <- list()
peak_idx <- 1L
add_peak <- function(chr, start, width, strand, score) {
  peak_rows[[peak_idx]] <<- make_peak(sprintf("peak%02d", peak_idx), chr, start, width, strand, score)
  peak_idx <<- peak_idx + 1L
}

# 1) 20 个启动子峰：位于某基因 TSS 附近（±2kb 内）。
#    其中 8 个高分峰取自 regulation 类基因，形成可解释的分类富集信号。
top_promoter <- sample(which(genes$functional_class == "regulation"), 8)
other_promoter <- sample(setdiff(seq_len(nrow(genes)), top_promoter), 12)
promoter_genes <- c(top_promoter, other_promoter)
for (i in seq_along(promoter_genes)) {
  g <- promoter_genes[i]
  chr <- genes$seqnames[g]
  width <- sample(150:350, 1)
  offset <- sample(-1500:1500, 1)
  start <- max(1L, tss[g] + offset)
  strand <- sample(c("+", "-"), 1)
  score <- if (i <= 8) sample(800:950, 1) else sample(420:700, 1)
  add_peak(chr, start, width, strand, score)
}

# 2) 20 个基因体内峰：位于基因区间内部。
body_genes <- sample(setdiff(seq_len(nrow(genes)), promoter_genes), 20)
for (g in body_genes) {
  chr <- genes$seqnames[g]
  width <- sample(150:400, 1)
  max_start <- max(genes$start[g], genes$end[g] - width + 1L)
  start <- sample(genes$start[g]:max_start, 1)
  strand <- sample(c("+", "-"), 1)
  add_peak(chr, start, width, strand, sample(220:620, 1))
}

# 3) 30 个远端峰：位于基因下游 5–45kb（撞击 5/10/25/50kb 阈值）。
distal_genes <- sample(setdiff(seq_len(nrow(genes)), c(promoter_genes, body_genes)), 30, replace = TRUE)
for (g in distal_genes) {
  chr <- genes$seqnames[g]
  len <- unname(chrom_lengths[[chr]])
  width <- sample(150:500, 1)
  start <- genes$end[g] + sample(5000:45000, 1)
  start <- min(start, len - width)
  strand <- sample(c("+", "-"), 1)
  add_peak(chr, start, width, strand, sample(120:560, 1))
}

# 4) 20 个基因沙漠峰：从各染色体最后一个基因末端向下游按 6/12/20/35/60kb 布置，
#    使 5/10/25/50kb 四个距离阈值都有可观察的分配差异。
for (chr in names(chrom_lengths)) {
  len <- unname(chrom_lengths[[chr]])
  last_end <- max(genes$end[genes$seqnames == chr])
  for (off in c(6000L, 12000L, 20000L, 35000L, 60000L)) {
    st <- min(last_end + off, len - 600L)
    add_peak(chr, st, sample(150:500, 1), sample(c("+", "-"), 1), sample(100:480, 1))
  }
}

peaks <- do.call(rbind, peak_rows)
peaks$peak_id <- sprintf("peak%02d", seq_len(nrow(peaks)))
rownames(peaks) <- NULL

write.csv(genes, "data/gene_model_a2.csv", row.names = FALSE)
write.csv(peaks, "data/chip_peaks_a2.csv", row.names = FALSE)

cat("wrote", nrow(genes), "genes and", nrow(peaks), "peaks\n")
