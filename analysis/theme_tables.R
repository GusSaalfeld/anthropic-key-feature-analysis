# Tables for the draft themes: every theme feature as measured by both taggers (MAT and MFTE), side by side
# (2026-12-02; replaces theme_tables.py). Writes key feature results/theme tables.md.
# Input: all_features.csv, paired_article_vs_paper.csv (key_features.R), mfte_all_features.csv (mfte_features.R),
# team_robustness.csv (team_robustness.R), data/themes.csv, and two outputs of checks that are no longer rerun
# (frozen/README.md): validation/T3_length_windows.csv (flag L) and split_half.csv (flag H).  Run: Rscript analysis/theme_tables.R

source("analysis/common.R")
A <- read_res("all_features.csv"); rownames(A) <- A$feature
P <- read_res("paired_article_vs_paper.csv"); rownames(P) <- P$feature
M <- read_res("mfte_all_features.csv"); rownames(M) <- M$feature
W <- read_res("validation/T3_length_windows.csv"); rownames(W) <- W$feature
TR <- read_res("team_robustness.csv"); SH <- read_res("split_half.csv")
TH <- read_data("themes.csv")

checks <- function(f, comp) {             # flags for a MAT feature key against comp; "" if not key or not a MAT feature
  col <- paste("d Anthropic vs", comp)
  if (is.na(f) || !f %in% A$feature || !key_in(A[f, col], sign(A[f, col]))) return("")
  full <- A[f, col]; fl <- character()
  if (f %in% W$feature) { w <- W[f, paste("Anthropic vs", comp, "window")]; if (!key_in(w, sign(full))) fl <- c(fl, "L") }
  t <- TR[TR$feature == f & TR$comparison == paste("Anthropic vs", comp), ]
  if (nrow(t) && !identical(t$verdict[1], "holds")) fl <- c(fl, "T")
  if (nrow(t) && !isTRUE(t$`jackknife beyond 0.5`[1])) fl <- c(fl, "J")
  h <- SH[SH$MAT == f & SH$vs == comp, ]
  if (nrow(h) && isTRUE(h$`% random splits both halves key`[1] < 80)) fl <- c(fl, "H")
  if (length(fl)) paste(fl, collapse = ",") else "ok"
}
mat_cell <- function(f, comp) {
  if (is.na(f) || !f %in% A$feature) return("-")
  col <- paste("d Anthropic vs", comp)
  paste0(f2(A[f, col]), mark(A[f, col], A[f, paste(col, "CI low")], A[f, paste(col, "CI high")], A[f, paste("delta Anthropic vs", comp)]))
}
mfte_cell <- function(f, comp) {
  if (!is.na(f) && f %in% FROM_MFTE) return(mat_cell(f, comp))
  if (is.na(f) || !f %in% M$feature) return("-")
  paste0(f2(M[f, paste("d Anthropic vs", comp)]), M[f, paste("key Anthropic vs", comp)])
}
test_cells <- function(mat, mf) {
  out <- vapply(c("DeepMind", "OpenAI", "Anthropic 2024-25"), function(comp) {
    col <- paste("d Anthropic vs", comp)
    if (!is.na(mat) && mat %in% A$feature) f2(A[mat, col])
    else if (!is.na(mf) && mf %in% FROM_MFTE) f2(A[mf, col])
    else if (!is.na(mf) && mf %in% M$feature) paste0(f2(M[mf, col]), "m") else "-"
  }, "")
  k <- if (!is.na(mat) && mat %in% P$feature) mat else if (!is.na(mf) && mf %in% FROM_MFTE) mf else NA
  c(out, if (!is.na(k)) sprintf("%s (%d/%d)", f2(P[k, "d_av"]), P[k, "pairs article higher"], P[k, "pairs"])
         else if (!is.na(mf) && mf %in% M$feature) sprintf("%s (%s)m", f2(M[mf, "paired d (article vs paper)"]), M[mf, "pairs article higher"]) else "-")
}
L <- c("# Theme tables: both taggers", "",
       "d = Cohen's d, positive = more in Anthropic. * = robust (95% cluster-robust interval beyond 0.5 and |Cliff's delta| >= 0.33",
       "in the same direction); ~ = key (|d| > 0.5) but not robust; no mark = not key. \"-\" = the tagger does not count this feature.",
       "Tests (DeepMind, OpenAI, 2024-25, own paper) are MAT's where MAT counts the feature, otherwise MFTE's (marked m).",
       "Checks (MAT features key against that corpus; \"ok\" = passes all that apply):",
       "  L = falls below 0.5 when every text is cut to one random 400-word window (validation T3; 19 headline features only)",
       "  T = falls below 0.5 when one research team is left out (team_robustness.csv)",
       "  J = the team-jackknife 95% interval is not wholly beyond 0.5 (team_robustness.csv)",
       "  H = near the cut-off in half-samples: key in both halves in fewer than 80% of 1,000 random half-samples",
       "      (split_half.csv; computed once, not rerun: frozen/README.md)", "")
for (tn in unique(TH$`theme name`)) {
  rows <- TH[TH$`theme name` == tn, ]
  L <- c(L, paste("##", tn), "", "| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |",
         "|---|---|---|---|---|---|---|---|---|---|---|")
  for (i in seq_len(nrow(rows))) {
    mat <- rows$MAT[i]; mf <- rows$MFTE[i]; t <- test_cells(mat, mf)
    cs <- checks(mat, "SPR"); cm <- checks(mat, "MICUSP")
    L <- c(L, sprintf("| %s | %s | %s | %s | %s | %s / %s | %s | %s | %s | %s | %s |", rows$label[i], mat_cell(mat, "SPR"), mfte_cell(mf, "SPR"),
                      mat_cell(mat, "MICUSP"), mfte_cell(mf, "MICUSP"), if (cs == "") "-" else cs, if (cm == "") "-" else cm,
                      t[1], t[2], t[3], t[4], ifelse(is.na(rows$note[i]), "", rows$note[i])))
  }
  L <- c(L, "")
}
writeLines(L, file.path(RES, "theme tables.md"))
