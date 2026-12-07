# Taggers' accuracy from the hand-coded sheet (analysis/4-coding/tagger-accuracy/tagger_accuracy_sheet.csv; drawn by
# make_sheets.R). Per feature and corpus:
#   precision  share of tagged instances that really are the feature (exact binomial 95% interval)
#   miss rate  share of untagged candidates that are the feature
#   recall     estimated: TP / (TP + FN), TP = tagged x precision, FN = candidates x miss rate; 95% interval from 20,000
#              draws of the two shares (Jeffreys beta distributions). Features whose word forms the tagger always tags
#              (it; will/would) have almost no candidates, so their recall is near 1 by construction.
# Rows left empty are not counted. Output: tagger_accuracy.txt (this folder).
# Run from the project root: Rscript scripts/coding/tagger_accuracy.R   (add --test to try it before coding:
# it codes every tagged row Y and every 5th candidate Y)
source("scripts/analysis/common.R")
TEST <- "--test" %in% commandArgs(trailingOnly = TRUE)
H <- "analysis/4-coding/tagger-accuracy"
K <- read.csv(file.path(H, "key.csv"), stringsAsFactors = FALSE); N <- read.csv(file.path(H, "counts.csv"), stringsAsFactors = FALSE)
S <- read.csv(file.path(H, "tagger_accuracy_sheet.csv"), stringsAsFactors = FALSE, check.names = FALSE)
S$code <- toupper(substr(trimws(S$`your code (Y/N, empty if unsure)`), 1, 1))
if (TEST) S$code <- ifelse(K$sample[match(S$id, K$id)] == "tagged", "Y", ifelse(S$id %% 5 == 0, "Y", "N"))
D <- merge(K, S[c("id", "code")], by = "id"); D <- D[D$code %in% c("Y", "N"), ]
set.seed(2022)
L <- c(sprintf("Taggers' accuracy, hand-checked%s. Coded rows: %d of %d.", if (TEST) " - TEST MODE (invented codes)" else "", nrow(D), nrow(K)), "",
       sprintf("%-24s %-9s %-6s %22s %22s %22s", "feature", "corpus", "tagger", "precision [95%]", "miss rate [95%]", "recall est. [95%]"))
rows <- list()
for (i in seq_len(nrow(N))) {
  f <- N$feature[i]; cp <- N$corpus[i]
  tg <- D[D$feature == f & D$corpus == cp & D$sample == "tagged", ]; cd <- D[D$feature == f & D$corpus == cp & D$sample == "candidate", ]
  py <- sum(tg$code == "Y"); pn <- nrow(tg); my <- sum(cd$code == "Y"); mn <- nrow(cd)
  pr <- if (pn) c(py / pn, binom.test(py, pn)$conf.int) else rep(NA, 3)
  mr <- if (mn) c(my / mn, binom.test(my, mn)$conf.int) else c(0, NA, NA)
  sp <- if (pn) rbeta(20000, py + 0.5, pn - py + 0.5) else rep(NA, 20000)
  sm <- if (mn) rbeta(20000, my + 0.5, mn - my + 0.5) else rep(0, 20000)
  rc <- (N$tagged[i] * sp) / (N$tagged[i] * sp + N$candidates[i] * sm)
  re <- c((N$tagged[i] * pr[1]) / (N$tagged[i] * pr[1] + N$candidates[i] * mr[1]), quantile(rc, c(0.025, 0.975), na.rm = TRUE))
  fmt <- function(x) if (is.na(x[1])) sprintf("%22s", "-") else sprintf("%5.0f%% [%3.0f-%3.0f%%]%5s", 100 * x[1], 100 * x[2], 100 * x[3], "")
  L <- c(L, sprintf("%-24s %-9s %-6s %s %s %s   (n %d / %d)", f, cp, N$tagger[i], fmt(pr), fmt(mr), fmt(re), pn, mn))
  rows[[i]] <- data.frame(feature = f, corpus = cp, tagger = N$tagger[i], precision = pr[1], precision_lo = pr[2], precision_hi = pr[3],
                          miss_rate = mr[1], recall = re[1], recall_lo = re[2], recall_hi = re[3], n_tagged = pn, n_candidates = mn)
}
if (!TEST) { writeLines(L, file.path(H, "tagger_accuracy.txt")); write_exact(do.call(rbind, rows), file.path(H, "tagger_accuracy.csv")) }
cat(L, sep = "\n")
