# Multidimensional analysis (Biber 1988) from MAT's Dimensions files (2026-12-02; replaces dimensions.py).
# MAT scores every text on Biber's six dimensions and names its closest text type (Biber 1989):
#   1 Involved (+) vs informational (-) production   2 Narrative (+) vs non-narrative concerns
#   3 Context-independent / explicit (+) vs situation-dependent reference (MAT's manual: less reliable)
#   4 Overt expression of persuasion   5 Abstract (+) vs non-abstract information   6 On-line informational elaboration
# d and its 95% interval as in key_features.R (chapter formula; cluster-robust CR2 with Anthropic's teams as clusters,
# every other text its own cluster). Paired: each article against its own paper, d_av with a percentile bootstrap over pairs.
# Input: per_text_dimensions.csv (load_data.R). Output: dimensions.csv and dimensions.txt.  Run: Rscript analysis/dimensions.R

source("analysis/common.R"); suppressMessages(library(boot))
dm <- read_pt("per_text_dimensions.csv")
by <- split(dm[dm$corpus %in% CORPORA, ], dm$corpus[dm$corpus %in% CORPORA])
DIMS <- paste0("Dimension", 1:6)
P13 <- Filter(function(p) p[1] != "DeepMind" || p[2] != "OpenAI", PAIRS)
E <- do.call(rbind, lapply(P13, function(p) compare(by[[p[1]]], by[[p[2]]], DIMS, p[1], p[2])))

pr <- paired(by, DIMS); common <- pr$common; Aa <- pr$A; Pp <- pr$P
set.seed(2022)
b <- boot(seq_along(common), function(d, i) d_av(Aa[i, , drop = FALSE], Pp[i, , drop = FALSE]), R = 2000)
pci <- t(apply(b$t, 2, quantile, c(0.025, 0.975)))

res <- data.frame(dimension = DIMS, label = DIM_LABELS)
for (c in CORPORA) { res[[paste(c, "mean")]] <- colMeans(by[[c]][DIMS]); res[[paste(c, "sd")]] <- apply(by[[c]][DIMS], 2, sd) }
for (p in P13) {
  t <- paste(p[2], "vs", p[1]); e <- E[E$comparison == t, ][match(DIMS, E$feature[E$comparison == t]), ]
  res[[paste("d", t)]] <- e$d; res[[paste("d", t, "CI low")]] <- e$lo; res[[paste("d", t, "CI high")]] <- e$hi
}
res$`paired d_av article vs paper` <- d_av(Aa, Pp); res$`paired CI low` <- pci[, 1]; res$`paired CI high` <- pci[, 2]
res$`pairs article higher` <- sprintf("%d/%d", colSums(Aa > Pp), length(common))
write_exact(res, file.path(RES, "dimensions.csv"))

L <- c("Biber's (1988) dimensions, scored by MAT. Positive d = higher score in the first-named corpus.",
       "95% intervals: cluster-robust (CR2; Anthropic's 7 teams as clusters), every other text its own cluster.",
       paste0("Corpora: ", paste0(CORPORA, " (", vapply(CORPORA, function(c) nrow(by[[c]]), 0), " texts)", collapse = ", ")))
for (i in seq_along(DIMS)) {
  r <- res[i, ]
  L <- c(L, "", sprintf("%s: %s", DIMS[i], DIM_LABELS[i]),
         paste0("  means: ", paste(sprintf("%s %s (SD %.2f)", CORPORA, f2(unlist(r[paste(CORPORA, "mean")])), unlist(r[paste(CORPORA, "sd")])), collapse = ", ")))
  for (p in P13) { t <- paste(p[2], "vs", p[1])
    L <- c(L, sprintf("  %-30s d = %s [%s, %s]", t, f2(r[[paste("d", t)]]), f2(r[[paste("d", t, "CI low")]]), f2(r[[paste("d", t, "CI high")]]))) }
  L <- c(L, sprintf("  %-30s d = %s [%s, %s]  (article higher in %s pairs; bootstrap over pairs)", "article vs own paper",
                    f2(r$`paired d_av article vs paper`), f2(r$`paired CI low`), f2(r$`paired CI high`), r$`pairs article higher`))
}
L <- c(L, "", "Closest text type (Biber 1989), share of texts:")
for (c in CORPORA) { tt <- sort(table(by[[c]]$`Closest Text Type`), decreasing = TRUE)
  L <- c(L, sprintf("  %-17s %s", c, paste(sprintf("%s %.0f%%", names(tt), 100 * tt / sum(tt)), collapse = ", "))) }
writeLines(L, file.path(RES, "dimensions.txt")); cat(L[1:12], sep = "\n")
