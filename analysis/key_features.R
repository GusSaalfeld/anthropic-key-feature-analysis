# Key feature analysis (Egbert & Biber 2023; Biber & Egbert 2018), following Batchelor & Smith (2026), with MAT's
# features plus the three semantic classes of Biber (2006) from MFTE (2026-12-02; replaces key_features.py and
# effect_sizes.R, archived in frozen/).
#
# d       Cohen's d as written in the chapter: (M2 - M1) / sqrt((SD1^2 + SD2^2) / 2), 1 = reference, 2 = comparison,
#         so a positive d means "more frequent in the first-named corpus". Key = |d| > 0.5. Also reported: d with the
#         size-weighted SD (lsr::cohensD's default; the chapter names lsr but not the method). Both from effectsize.
# delta   Cliff's delta (effsize): |delta| >= 0.33 is "medium", the counterpart of d = 0.5 (Romano et al. 2006)
# 95% CI  check E, the method since 2026-12-02: cluster-robust (clubSandwich CR2, Satterthwaite df), clusters = an
#         Anthropic corpus's 7 research teams, every other text its own cluster. See analysis/common.R.
# *       robust: interval wholly beyond 0.5 and |delta| >= 0.33 in the same direction; ~ key but not robust
# MAT's TTR (types in the first 400 tokens) is compared over texts of 400+ tokens only. Lexical diversity computed
# from the texts (MATTR400, MATTR100, MTLD) is a check, not tagger output: not a key feature and not counted.
# Paired analysis: each article against the research paper it accompanies (20 pairs): d_av (difference / average
# of the two SDs), d_z, a 95% percentile bootstrap interval over pairs (boot, 2,000 resamples) and how many pairs
# have the article higher.
# Input: per_text_features.csv (load_data.R), data/chapter_key_features.csv (the chapter's Figure 8.1).
# Output (key feature results/): effect_sizes.csv (every comparison and feature, long), all_features.csv (wide),
# key_features.txt, chapter_features.csv, paired_article_vs_paper.csv, multiplicity.csv (Holm's correction of the robust
# test, since 2026-12-03).   Run: Rscript analysis/key_features.R

source("analysis/common.R"); suppressMessages(library(boot))
pt <- read_pt("per_text_features.csv")
pt <- pt[pt$corpus %in% CORPORA, ]
measures <- setdiff(names(pt), c("corpus", "team", "Filename"))
CHECK_ONLY <- c("MATTR400", "MATTR100", "MTLD")
features <- setdiff(measures, CHECK_ONLY)
CONSTRUCT <- c(TTR = "lexical diversity", NN = "nouns", nn_all_st = "nouns", nn_common = "nouns",
               "[PASS]" = "passives", "[PASS]+[BYPA]" = "passives")
by_corpus <- split(pt, pt$corpus)

# ---- effect sizes -----------------------------------------------------------------------------------------------
E <- do.call(rbind, lapply(PAIRS, function(p) compare(by_corpus[[p[1]]], by_corpus[[p[2]]], measures, p[1], p[2])))
write_exact(E, file.path(RES, "effect_sizes.csv"))

A <- data.frame(feature = measures, check.names = FALSE)
for (c in CORPORA) {
  A[[paste(c, "mean")]] <- vapply(measures, function(f) mean(by_corpus[[c]][[f]], na.rm = TRUE), 0)
  A[[paste(c, "sd")]] <- vapply(measures, function(f) sd(by_corpus[[c]][[f]], na.rm = TRUE), 0)
}
for (p in PAIRS) {
  lab <- paste(p[2], "vs", p[1]); e <- E[E$comparison == lab, ][match(measures, E$feature[E$comparison == lab]), ]
  col <- paste("d", lab)
  A[[col]] <- e$d; A[[paste(col, "CI low")]] <- e$lo; A[[paste(col, "CI high")]] <- e$hi
  A[[paste(col, "CI method")]] <- e$method; A[[paste(col, "(size-weighted SD)")]] <- e$d_weighted
  A[[paste("delta", lab)]] <- e$delta
}
write_exact(A, file.path(RES, "all_features.csv"))
rownames(A) <- A$feature

# ---- expected number of key features by chance ------------------------------------------------------------------
# n / design effect, design effect = 1 + (m - 1) x ICC(1): m = size-weighted mean team size, ICC(1) = one-way ANOVA
# intraclass correlation of the feature across teams. Corpora without teams: n. Every quantity is computed over the
# texts that have a value for the feature (TTR is missing for texts under 400 tokens).
eff_n <- function(df) {
  teamed <- !all(is.na(df$team))
  vapply(features, function(f) {
    ok <- !is.na(df[[f]]); x <- df[[f]][ok]; n <- length(x)
    if (!teamed) return(n)
    tm <- df$team[ok]; sizes <- as.numeric(table(tm)); k <- length(sizes)
    if (k < 2) return(n)
    m <- sum(sizes^2) / n; k0 <- (n - sum(sizes^2) / n) / (k - 1)
    gm <- tapply(x, tm, mean)
    msb <- sum(sizes * (gm[names(table(tm))] - mean(x))^2) / (k - 1)
    msw <- sum((x - gm[tm])^2) / (n - k)
    icc <- if (msb + (k0 - 1) * msw > 0) max(0, (msb - msw) / (msb + (k0 - 1) * msw)) else 0
    n / (1 + (m - 1) * icc)
  }, 0)
}

# ---- key_features.txt -------------------------------------------------------------------------------------------
unit <- function(f) ifelse(f %in% c("nn_proper", "nn_common", "all_def_art", "vb_comm", "jj_time", "nn_place", "nn_all_st"),
                           "per 1,000 words", ifelse(f == "AWL", "letters", ifelse(f == "TTR", "types in first 400 tokens",
                           "per 100 tokens")))
L <- c(paste0("Corpora: ", paste0(CORPORA, " (", vapply(CORPORA, function(c) nrow(by_corpus[[c]]), 0), " texts)", collapse = ", ")),
       "Key features: |d| > 0.5. Positive d = more frequent in the first-named corpus.",
       "[95% CI] = cluster-robust interval (clubSandwich CR2, Satterthwaite df): clusters are the 7 research teams of an",
       "Anthropic corpus and every other text on its own (check E, the method).",
       "All decisions are made on unrounded values; numbers are rounded only for printing.",
       "\"*\" = robust: the whole interval is beyond 0.5 and |Cliff's delta| >= 0.33 in the same direction; \"~\" = key but not robust.",
       "delta = Cliff's delta; \"(weak)\" = |delta| < 0.33 or the other direction. TTR is compared over texts of 400+ tokens only.",
       "Lexical diversity computed from the texts (MATTR400, MATTR100, MTLD) is not tagger output: not a key feature, not counted.",
       "Counts: \"constructs\" counts each construct once (nouns: NN, nn_all_st, nn_common; passives: [PASS], [PASS]+[BYPA]).",
       "Chance: expected number of features passing |d| > 0.5 if no feature truly differed, with each corpus's size reduced by",
       "its team clustering (design effect 1 + (m - 1) x ICC per feature, Anthropic corpora only).",
       "Multiple comparisons: the * marks are not adjusted. The last line of each block applies Holm's correction over all the",
       "comparison's features: the robust features still beyond 0.5, and the key features still different from zero",
       "(two-sided, family-wise 5%; multiplicity.csv).")
MC <- list()
for (p in PAIRS) {
  ref <- p[1]; comp <- p[2]; col <- paste("d", comp, "vs", ref)
  k <- A[A$feature %in% features & !is.na(A[[col]]) & abs(A[[col]]) > KEY, ]; k <- k[order(-k[[col]]), ]
  se2 <- 1 / eff_n(by_corpus[[ref]]) + 1 / eff_n(by_corpus[[comp]])
  chance <- sum(2 * (1 - pnorm(KEY / sqrt(se2))))
  naive <- length(features) * 2 * (1 - pnorm(KEY / sqrt(1 / nrow(by_corpus[[ref]]) + 1 / nrow(by_corpus[[comp]]))))
  ncon <- length(unique(ifelse(k$feature %in% names(CONSTRUCT), CONSTRUCT[k$feature], k$feature)))
  L <- c(L, "", sprintf("=== %s vs %s: %d key features, %d constructs  (n = %d vs %d; about %.1f would pass |d| > 0.5 by chance with team clustering, %.1f without) ===",
                        comp, ref, nrow(k), ncon, nrow(by_corpus[[comp]]), nrow(by_corpus[[ref]]), chance, naive))
  for (i in seq_len(nrow(k))) {
    r <- k[i, ]; d <- r[[col]]; lo <- r[[paste(col, "CI low")]]; hi <- r[[paste(col, "CI high")]]; dl <- r[[paste("delta", comp, "vs", ref)]]
    weak <- if (abs(dl) >= DELTA && sign(dl) == sign(d)) "" else " (weak)"
    L <- c(L, sprintf("  %-16s d = %s [%s, %s] %s  delta %s%-7s  (%s %.2f vs %s %.2f %s)", r$feature, f2(d), f2(lo), f2(hi),
                      mark(d, lo, hi, dl), f2(dl), weak, comp, r[[paste(comp, "mean")]], ref, r[[paste(ref, "mean")]], unit(r$feature)))
  }
  L <- c(L, paste0("  check, not tagger output (length-independent lexical diversity): ",
                   paste(sprintf("%s %s [%s, %s]", CHECK_ONLY, f2(A[CHECK_ONLY, col]), f2(A[CHECK_ONLY, paste(col, "CI low")]),
                                 f2(A[CHECK_ONLY, paste(col, "CI high")])), collapse = "; ")))
  # Multiple comparisons (2026-12-03): Holm's correction over every tagger feature of the comparison (holm_check(),
  # analysis/common.R), from the standard errors and df compare() kept. Reported beside the * marks, with the weaker claim that
  # d differs from zero, so that a feature not shown to be beyond 0.5 is not read as no difference.
  e <- pick(E, paste(comp, "vs", ref), features)
  rob <- robust(e$d, e$lo, e$hi, e$delta); h <- holm_check(e$d, e$se, e$df, e$delta)
  MC[[col]] <- cbind(data.frame(comparison = paste(comp, "vs", ref), feature = features, d = e$d, se = e$se, df = e$df,
                                robust = rob), h)
  rob_h <- h[["robust after Holm"]]
  L <- c(L, sprintf("  multiple comparisons (Holm over the %d features): %d of the %d robust features stay robust, and %d of the %d key features differ from zero%s",
                    sum(!is.na(h$p)), sum(rob_h), sum(rob), sum(h[["key after Holm"]]), sum(h$key),
                    if (any(rob & !rob_h)) paste0("; not robust after Holm: ", paste(features[rob & !rob_h], collapse = ", ")) else ""))
}
write_exact(do.call(rbind, MC), file.path(RES, "multiplicity.csv"))

# ---- the chapter's 22 features: replication and where Anthropic sits -------------------------------------------
TH <- read_data("chapter_key_features.csv")
ci_txt <- function(f, col) sprintf("[%s, %s]", f2(A[f, paste(col, "CI low")]), f2(A[f, paste(col, "CI high")]))
for (pair in list(c("d SPR vs MICUSP", "MAT d (SPR vs MICUSP)"), c("d Anthropic vs SPR", "d Anthropic vs SPR"),
                  c("d Anthropic vs MICUSP", "d Anthropic vs MICUSP"), c("d Anthropic vs Papers", "d Anthropic vs Papers"),
                  c("d Papers vs MICUSP", "d Papers vs MICUSP"))) {
  f <- TH$`MAT feature`
  TH[[pair[2]]] <- A[f, pair[1]]; TH[[paste(pair[2], "95% CI")]] <- ci_txt(f, pair[1])
  TH[[paste(pair[2], "(size-weighted SD)")]] <- A[f, paste(pair[1], "(size-weighted SD)")]
}
rep_d <- TH$`MAT d (SPR vs MICUSP)`; ms <- A[TH$`MAT feature`, "SPR mean"]; mm <- A[TH$`MAT feature`, "MICUSP mean"]
ma <- A[TH$`MAT feature`, "Anthropic mean"]
# 0 = at the student-report mean, 1 = at the press-release mean; blank where the two registers do not differ (|d| < 0.3)
TH$`Anthropic position (0 = MICUSP, 1 = SPR)` <- ifelse(abs(rep_d) >= 0.3, (ma - mm) / (ms - mm), NA)
ds <- TH$`d Anthropic vs SPR`; dm <- TH$`d Anthropic vs MICUSP`           # |d| <= 0.2 counts as no real difference
TH$`Anthropic reading` <- ifelse(abs(rep_d) < 0.3, "SPR and MICUSP do not differ (MAT)",
  ifelse(abs(ds) <= 0.2 & abs(dm) <= 0.2, "like both", ifelse(abs(ds) <= 0.2, "like SPR", ifelse(abs(dm) <= 0.2, "like MICUSP",
  ifelse(sign(ds) != sign(dm), ifelse(abs(ds) < abs(dm), "between, nearer SPR", "between, nearer MICUSP"),
         paste0(ifelse(abs(ds) < abs(dm), "beyond SPR", "beyond MICUSP"), ifelse(ds > 0, " (higher)", " (lower)")))))))
write_exact(TH, file.path(RES, "chapter_features.csv"))

# ---- paired: each article against its own paper ---------------------------------------------------------------
pr <- paired(by_corpus, features); common <- pr$common; Aa <- pr$A; Pp <- pr$P
set.seed(2022)
b <- boot(seq_along(common), function(d, i) d_av(Aa[i, , drop = FALSE], Pp[i, , drop = FALSE]), R = 2000)
ci <- t(apply(b$t, 2, quantile, c(0.025, 0.975), na.rm = TRUE))
diff <- Aa - Pp
PA <- data.frame(feature = features, `article mean` = colMeans(Aa, na.rm = TRUE), `paper mean` = colMeans(Pp, na.rm = TRUE),
                 `mean difference` = colMeans(diff, na.rm = TRUE),
                 d_av = d_av(Aa, Pp), `d_av CI low` = ci[, 1], `d_av CI high` = ci[, 2], d_z = colMeans(diff, na.rm = TRUE) / apply(diff, 2, sd, na.rm = TRUE),
                 `pairs article higher` = colSums(diff > 0, na.rm = TRUE), pairs = length(common), check.names = FALSE)
write_exact(PA, file.path(RES, "paired_article_vs_paper.csv"))
k <- PA[!is.na(PA$d_av) & abs(PA$d_av) > KEY, ]; k <- k[order(-k$d_av), ]
L <- c(L, "", sprintf("=== Paired: each article vs its own paper (%d pairs): %d key features (|d_av| > 0.5) ===", length(common), nrow(k)),
       "    d_av [95% bootstrap CI over pairs]  d_z  pairs where the article is higher")
for (i in seq_len(nrow(k))) {
  r <- k[i, ]
  L <- c(L, sprintf("  %-16s d_av = %s [%s, %s] %s  d_z = %s  %d/%d  (article %.2f vs paper %.2f)", r$feature, f2(r$d_av),
                    f2(r$`d_av CI low`), f2(r$`d_av CI high`), if (r$`d_av CI low` > KEY || r$`d_av CI high` < -KEY) "*" else "?",
                    f2(r$d_z), r$`pairs article higher`, r$pairs, r$`article mean`, r$`paper mean`))
}
writeLines(L, file.path(RES, "key_features.txt"))
cat(sprintf("key_features.R: %d measures, %d comparisons; methods: %s\n", length(measures), length(PAIRS),
            paste(names(table(E$method)), table(E$method), collapse = ", ")))
