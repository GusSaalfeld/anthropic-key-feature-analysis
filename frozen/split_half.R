# Split-half check of the themes (R version of split_half.py, 2026-12-02; same method and output).
# The themes were drafted from all 110 articles. Here the articles are split in two, and each half is compared with
# the press releases (SPR) and the student reports (MICUSP) on its own:
#   date split     the first 55 articles by date against the last 55 (the team mix differs between them, so this is
#                  not a test of change over time)
#   random splits  1,000 random halves, stratified by team (each team split as evenly as possible)
# For every MAT theme feature key against a corpus in the full data: d in each date half, and the share of random
# splits in which BOTH halves are key in the full data's direction (flag H below 80%).
# Select in one half, test in the other: in each random split, the share of features key in half A that are key
# again, in the same direction, in half B - for all tagger features (the fair figure) and for theme features (not
# independent, because the themes were chosen from all 110 articles).
# d: the chapter's formula. Values unrounded in the CSV. Random halves come from R's generator (set.seed(2022)),
# so the percentages differ slightly from the Python version's.
# Input: per_text_features.csv, theme_features.csv (export_per_text.py). Output: split_half.csv and .txt.

res <- "key feature results"; KEY <- 0.5
pt <- read.csv(file.path(res, "per_text_features.csv"), check.names = FALSE, stringsAsFactors = FALSE)
th <- read.csv(file.path(res, "theme_features.csv"), stringsAsFactors = FALSE)
th <- th[th$theme %in% as.character(1:7) & th$MAT != "", ]
th <- th[!duplicated(th[, c("theme", "label", "MAT")]), ]
feats <- setdiff(names(pt), c("corpus", "team", "Filename", "MATTR400", "MATTR100", "MTLD"))
A <- pt[pt$corpus == "Anthropic", ]; A$date <- substr(A$Filename, 1, 10)
stopifnot(nrow(A) == 110, all(th$MAT %in% feats))
dfun <- function(x, y) { x <- x[!is.na(x)]; y <- y[!is.na(y)]; (mean(y) - mean(x)) / sqrt((var(x) + var(y)) / 2) }
ok <- function(x, s) !is.na(x) & abs(x) > KEY & sign(x) == s

ord <- order(A$date); early <- ord[1:55]; late <- ord[56:110]
set.seed(2022)
halves <- replicate(1000, {
  a <- unlist(lapply(split(seq_len(nrow(A)), A$team), function(i) {
    i <- if (length(i) > 1) sample(i) else i
    i[seq_len(if (runif(1) < 0.5) length(i) %/% 2 else (length(i) + 1) %/% 2)]
  }))
  list(a, setdiff(seq_len(nrow(A)), a))
}, simplify = FALSE)

rows <- list()
for (k in seq_len(nrow(th))) {
  f <- th$MAT[k]
  for (ref in c("SPR", "MICUSP")) {
    R <- pt[pt$corpus == ref, f]
    full <- dfun(R, A[[f]]); if (abs(full) <= KEY) next
    s <- sign(full)
    both <- mean(vapply(halves, function(h) ok(dfun(R, A[[f]][h[[1]]]), s) & ok(dfun(R, A[[f]][h[[2]]]), s), TRUE))
    de <- dfun(R, A[[f]][early]); dl <- dfun(R, A[[f]][late])
    rows[[length(rows) + 1]] <- data.frame(theme = th$theme[k], feature = th$label[k], MAT = f, vs = ref,
      `d (all 110)` = full, `d first 55 by date` = de, `d last 55 by date` = dl,
      `date halves both key` = ok(de, s) & ok(dl, s), `% random splits both halves key` = 100 * both, check.names = FALSE)
  }
}
SH <- do.call(rbind, rows)
write.csv(SH, file.path(res, "split_half.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# select in one half, test in the other
sel <- list()
for (ref in c("SPR", "MICUSP")) {
  Rm <- as.matrix(pt[pt$corpus == ref, feats]); X <- as.matrix(A[, feats])
  rmean <- colMeans(Rm, na.rm = TRUE); rvar <- apply(Rm, 2, var, na.rm = TRUE)
  dh <- function(i) (colMeans(X[i, , drop = FALSE], na.rm = TRUE) - rmean) /
    sqrt((apply(X[i, , drop = FALSE], 2, var, na.rm = TRUE) + rvar) / 2)
  isth <- feats %in% th$MAT; cnt <- c(all_k = 0, all_h = 0, th_k = 0, th_h = 0)
  for (h in halves) {
    d1 <- dh(h[[1]]); d2 <- dh(h[[2]])
    k1 <- !is.na(d1) & abs(d1) > KEY; held <- k1 & !is.na(d2) & abs(d2) > KEY & sign(d1) == sign(d2)
    cnt <- cnt + c(sum(k1), sum(held), sum(k1 & isth), sum(held & isth))
  }
  sel[[ref]] <- cnt
}
L <- c("Split-half check of the themes (split_half.R; 1,000 random team-stratified halves; set.seed(2022)).", "",
       "SELECT IN ONE HALF, TEST IN THE OTHER: of the features key in half A, the share also key, in the same direction, in half B.")
for (ref in names(sel)) { s <- sel[[ref]]
  L <- c(L, sprintf("  vs %-6s: all %d tagger features %.0f%% (on average %.1f key in half A); theme features %.0f%% (not independent: see below)",
                    ref, length(feats), 100 * s[2] / s[1], s[1] / 1000, 100 * s[4] / s[3])) }
L <- c(L, "  The figure for all features is the fair one. The theme features were chosen from all 110 articles, so",
       "  restricting the test to them brings back the selection it is meant to remove.", "",
       sprintf("Date split: first half %s to %s, second half %s to %s. The halves differ in team mix, so a change between them",
               min(A$date[early]), max(A$date[early]), min(A$date[late]), max(A$date[late])),
       "mixes time and team and cannot be read as change over the year:",
       paste0("  ", paste(sprintf("%s %d/%d", sort(unique(A$team)), as.integer(table(factor(A$team[early], sort(unique(A$team))))),
                                  as.integer(table(factor(A$team[late], sort(unique(A$team)))))), collapse = "; ")), "")
for (t in unique(SH$theme)) { s <- SH[SH$theme == t, ]
  L <- c(L, sprintf("Theme %s: %d key feature-comparisons; key in both random halves in 80%%+ of splits: %d; both date halves key: %d",
                    t, nrow(s), sum(s$`% random splits both halves key` >= 80), sum(s$`date halves both key`)),
         sprintf("  %-30s vs %-6s d %+.2f   date halves %+.2f / %+.2f   both halves key in %3.0f%% of random splits",
                 s$feature, s$vs, s$`d (all 110)`, s$`d first 55 by date`, s$`d last 55 by date`, s$`% random splits both halves key`)) }
writeLines(L, file.path(res, "split_half.txt")); cat(L[1:6], sep = "\n")
