# The second tagger: key feature analysis on MFTE 1.6.0.2's features (Le Foll & Shakir 2025), with the method of
# key_features.R (2026-12-02; replaces MFTE results/mfte_key_features.py, archived in frozen/). MFTE's per-100-words
# table converted to per 1,000 words; its default "mixed" table is not used (it normalises noun classes per 100
# nouns and so on, a different denominator from the chapter's). MFTE's TTR is not used: long texts were tagged in
# parts, so it is not the first 400 words of the text (the author's decision, 2026-12-02).
# Intervals and marks as in key_features.R (cluster-robust CR2; * robust, ~ key but not robust).
# Report sections:
#   A. Tagger cross-check: MFTE's versions of features MAT also counts, against the main analysis's d
#   B. The chapter's key features measured with MFTE
#   C. MFTE features key for press releases vs student reports that the chapter did not report
#   D. MFTE features the main analysis does not have, key for Anthropic against press releases and/or student reports
#   E. The theme features (data/themes.csv) measured by both taggers
# Input: per_text_mfte.csv (load_data.R), all_features.csv (key_features.R), data/mfte_features.csv (labels, MAT
# equivalents, the chapter's values), data/themes.csv.
# Output: key feature results/mfte_all_features.csv and mfte_report.txt.   Run: Rscript analysis/mfte_features.R

source("analysis/common.R")
mt <- read_pt("per_text_mfte.csv")
info <- read_data("mfte_features.csv")
rownames(info) <- info$feature
lab <- function(f) ifelse(f %in% info$feature, info[f, "label"], f)
CORP <- CORPORA
by <- split(mt[mt$corpus %in% CORP, ], mt$corpus[mt$corpus %in% CORP])
FEATS <- setdiff(names(mt), c("corpus", "team", "Filename", "Words", "TTR", "MATTR400", "the", "NOMZ_any"))
MPAIRS <- list(c("MICUSP", "SPR"), c("SPR", "Anthropic"), c("MICUSP", "Anthropic"), c("Papers", "Anthropic"),
               c("DeepMind", "Anthropic"), c("OpenAI", "Anthropic"), c("Anthropic 2024-25", "Anthropic"))
E <- do.call(rbind, lapply(MPAIRS, function(p) compare(by[[p[1]]], by[[p[2]]], FEATS, p[1], p[2])))

res <- data.frame(feature = FEATS, label = lab(FEATS), `in main analysis as` = ifelse(is.na(info[FEATS, "MAT twin"]), "", info[FEATS, "MAT twin"]),
                  `overlaps main analysis` = ifelse(is.na(info[FEATS, "overlaps main analysis"]), "", info[FEATS, "overlaps main analysis"]),
                  check.names = FALSE)
for (p in MPAIRS) {
  t <- paste(p[2], "vs", p[1]); e <- E[E$comparison == t, ][match(FEATS, E$feature[E$comparison == t]), ]
  res[[paste("d", t)]] <- e$d; res[[paste("lo", t)]] <- e$lo; res[[paste("hi", t)]] <- e$hi
  res[[paste("delta", t)]] <- e$delta; res[[paste("key", t)]] <- mark(e$d, e$lo, e$hi, e$delta)
  res[[paste("se", t)]] <- e$se; res[[paste("df", t)]] <- e$df       # for Holm's correction (conservative_reading.R)
}
pr <- paired(by, FEATS); common <- pr$common; Aa <- pr$A; Pp <- pr$P
res$`paired d (article vs paper)` <- vapply(FEATS, function(f) dfun(Pp[, f], Aa[, f]), 0)
res$`pairs article higher` <- sprintf("%d/%d", colSums(Aa > Pp, na.rm = TRUE), length(common))
write_exact(res, file.path(RES, "mfte_all_features.csv"))

mat <- read_res("all_features.csv"); rownames(mat) <- mat$feature; rownames(res) <- res$feature
same <- function(a, b) (abs(a) <= KEY & abs(b) <= KEY) | (abs(a) > KEY & abs(b) > KEY & sign(a) == sign(b))
TW <- info[!is.na(info$`MAT twin`) & info$feature %in% FEATS & info$`MAT twin` %in% mat$feature &
           is.na(info$`same source as main analysis`), c("feature", "MAT twin")]
L <- c("MFTE 1.6.0.2 (extended tagset; Stanza POS tagging): the second tagger.",
       paste0("Corpora: ", paste(names(by), vapply(by, nrow, 0), collapse = ", ")),
       "d = the chapter's Cohen's d, positive = more in the first-named corpus; * robust (95% interval beyond 0.5 and |Cliff's delta| >= 0.33), ~ key but not robust.",
       "", "A. TAGGER CROSS-CHECK: MFTE and the main analysis (MAT + MFTE's three word classes) on the same features")
for (t in c("SPR vs MICUSP", "Anthropic vs SPR", "Anthropic vs MICUSP")) {
  x <- res[TW$feature, paste("d", t)]; y <- mat[TW$`MAT twin`, paste("d", t)]; ok <- !is.na(x) & !is.na(y)
  L <- c(L, sprintf("  %-20s r = %.2f over %d features; same key/not-key verdict in %d of %d", t, cor(x[ok], y[ok]), sum(ok),
                    sum(same(x[ok], y[ok])), sum(ok)))
  sp <- ok & !same(x, y)
  if (any(sp)) L <- c(L, paste0("    different verdict: ", paste(sprintf("%s MFTE %s vs main %s", lab(TW$feature[sp]), f2(x[sp]), f2(y[sp])), collapse = "; ")))
  big <- ok & same(x, y) & abs(x - y) >= 0.4
  if (any(big)) { o <- order(-abs(x - y)[big]); L <- c(L, paste0("    same verdict, d differs by 0.4 or more: ",
    paste(sprintf("%s MFTE %s vs main %s", lab(TW$feature[big])[o], f2(x[big][o]), f2(y[big][o])), collapse = "; "))) }
}
CH <- info[!is.na(info$`chapter feature`) & info$feature %in% FEATS, ]
CH <- CH[order(match(CH$`chapter feature`, read_data("chapter_key_features.csv")$`their feature`)), ]   # the chapter's order
L <- c(L, "", "B. THE CHAPTER'S KEY FEATURES MEASURED WITH MFTE (SPR vs MICUSP)", sprintf("  %-16s %8s %7s   (main analysis)", "feature", "chapter", "MFTE"))
mf <- res[CH$feature, "d SPR vs MICUSP"]
for (i in seq_len(nrow(CH))) {
  main <- if (!is.na(CH$`MAT twin`[i]) && CH$`MAT twin`[i] %in% mat$feature) sprintf("(%s)", f2(mat[CH$`MAT twin`[i], "d SPR vs MICUSP"])) else ""
  L <- c(L, sprintf("  %-16s %8s %7s   %s", CH$`chapter feature`[i], f2(CH$`chapter d`[i]), f2(mf[i]), main))
}
L <- c(L, sprintf("  correlation with the chapter: r = %.2f; key in MFTE (|d| > 0.5, same sign): %d of %d", cor(CH$`chapter d`, mf),
                  sum(abs(mf) > KEY & sign(mf) == sign(CH$`chapter d`)), nrow(CH)))
ex <- res[!is.na(res$`d SPR vs MICUSP`) & abs(res$`d SPR vs MICUSP`) > KEY & !res$feature %in% CH$feature, ]; ex <- ex[order(ex$`d SPR vs MICUSP`), ]
sub_in <- info[ex$feature, "reported by the chapter inside"]
L <- c(L, "", "C. CONSISTENCY WITH THE CHAPTER: MFTE features key for press releases vs students that are not among the",
       "   chapter's 22 key features (if the Biber Tagger counts the same feature, the chapter should have reported it)",
       sprintf("  %d of %d features: %s", nrow(ex), nrow(res), paste0(lab(ex$feature), " ", f2(ex$`d SPR vs MICUSP`), ex$`key SPR vs MICUSP`,
               ifelse(is.na(sub_in), "", paste0(" (inside the chapter's ", sub_in, ")")), collapse = "; ")))
nw <- res[res$`in main analysis as` == "" & (abs(res$`d Anthropic vs SPR`) > KEY | abs(res$`d Anthropic vs MICUSP`) > KEY) & !is.na(res$`d Anthropic vs SPR`), ]
nw <- nw[order(-pmax(abs(nw$`d Anthropic vs SPR`), abs(nw$`d Anthropic vs MICUSP`))), ]
cell <- function(r, t) paste0(f2(r[[paste("d", t)]]), r[[paste("key", t)]])
L <- c(L, "", "D. FEATURES NOT IN THE MAIN ANALYSIS, KEY FOR ANTHROPIC AGAINST PRESS RELEASES AND/OR STUDENT REPORTS",
       "   columns: vs SPR | vs students | SPR vs students | vs DeepMind | vs OpenAI | vs 2024-25 | paired vs papers (pairs article higher)")
for (i in seq_len(nrow(nw))) {
  r <- nw[i, ]
  L <- c(L, sprintf("  %-42s %7s | %7s | %7s | %7s | %7s | %7s | %s (%s)%s", substr(r$label, 1, 42), cell(r, "Anthropic vs SPR"),
                    cell(r, "Anthropic vs MICUSP"), cell(r, "SPR vs MICUSP"), cell(r, "Anthropic vs DeepMind"), cell(r, "Anthropic vs OpenAI"),
                    cell(r, "Anthropic vs Anthropic 2024-25"), f2(r$`paired d (article vs paper)`), r$`pairs article higher`,
                    if (r$`overlaps main analysis` != "") paste0("   [overlap: ", r$`overlaps main analysis`, "]") else ""))
}
no <- sum(nw$`overlaps main analysis` != "")
L <- c(L, sprintf("\n  %d features (%d new, %d overlapping a main-analysis feature). With %d features, a few key results are expected from noise alone; the * ones are the robust ones.",
                  nrow(nw), nrow(nw) - no, no, length(FEATS)))
th <- read_data("themes.csv")
th <- th[!is.na(th$MAT) & !is.na(th$MFTE) & th$MFTE %in% FEATS & th$MAT %in% mat$feature & !duplicated(th[c("MAT", "MFTE")]), ]
L <- c(L, "", "E. THE THEME FEATURES MEASURED BY BOTH TAGGERS (Anthropic vs SPR | Anthropic vs students; MAT -> MFTE)",
       "   ! = the two taggers give a different key/not-key verdict (|d| > 0.5, same sign)")
n_same <- 0; n_all <- 0
for (i in seq_len(nrow(th))) {
  cells <- vapply(c("Anthropic vs SPR", "Anthropic vs MICUSP"), function(t) {
    a <- mat[th$MAT[i], paste("d", t)]; b <- res[th$MFTE[i], paste("d", t)]; ok <- same(a, b)
    if (is.na(ok)) return(sprintf("%s -> %s (no d: not compared)", f2(a), f2(b)))   # a feature constant in both corpora
    n_same <<- n_same + ok; n_all <<- n_all + 1
    sprintf("%s -> %s%-1s%s", f2(a), f2(b), res[th$MFTE[i], paste("key", t)], if (ok) "" else " !")
  }, "")
  L <- c(L, sprintf("  %-2s %-34s %-22s | %s", th$theme[i], substr(th$label[i], 1, 34), cells[1], cells[2]))
}
L <- c(L, sprintf("  same verdict in %d of %d comparisons", n_same, n_all))
writeLines(L, file.path(RES, "mfte_report.txt"))
cat(sprintf("mfte_features.R: %d MFTE features, %d comparisons\n", length(FEATS), length(MPAIRS)))
