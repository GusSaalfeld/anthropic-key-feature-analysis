# Team robustness of every key feature (2026-12-02).
# For every tagger feature key in Anthropic vs the press releases, the student reports and DeepMind (|d| > 0.5):
#   - d recomputed 7 times, each time without one research team (leave-one-team-out)
#   - the team-jackknife interval: d +/- t(0.975, 6) x SE, SE = sqrt(6/7 x sum((d_i - mean d_i)^2)) - with few
#     clusters a common alternative to resampling, usually wider (Cameron, Gelbach & Miller 2008); flag J
#   - verdict: "holds" = key in the same direction without every single team; otherwise the teams it depends on
# d: the chapter's formula, effectsize::cohens_d(pooled_sd = FALSE). Values are not rounded.
# Input: key feature results/per_text_features.csv (load_data.R).
# Output: key feature results/team_robustness.csv and .txt.  Run: Rscript analysis/team_robustness.R

source("analysis/common.R")
pt <- read_pt("per_text_features.csv")
feats <- setdiff(names(pt), c("corpus", "team", "Filename", "MATTR400", "MATTR100", "MTLD"))   # tagger features
A <- pt[pt$corpus == "Anthropic", ]
teams <- sort(unique(A$team)); g <- length(teams)
stopifnot(g == 7, nrow(A) == 110)
dd <- function(x, y) { x <- x[!is.na(x)]; y <- y[!is.na(y)]
  if (length(x) < 2 || length(y) < 2 || (sd(x) == 0 && sd(y) == 0)) return(NA_real_)
  suppressWarnings(cohens_d(y, x, pooled_sd = FALSE, ci = NULL)$Cohens_d) }

rows <- list()
for (ref in c("SPR", "MICUSP", "DeepMind")) {
  R <- pt[pt$corpus == ref, ]
  for (f in feats) {
    full <- dd(R[[f]], A[[f]])
    if (is.na(full) || abs(full) <= KEY) next
    loo <- vapply(teams, function(tm) dd(R[[f]], A[[f]][A$team != tm]), 0)
    se <- sqrt((g - 1) / g * sum((loo - mean(loo))^2)); tc <- qt(0.975, g - 1)
    lo <- full - tc * se; hi <- full + tc * se
    fails <- teams[!(abs(loo) > KEY & sign(loo) == sign(full))]
    rows[[length(rows) + 1]] <- data.frame(
      comparison = paste("Anthropic vs", ref), feature = f, d = full,
      `min d (one team out)` = loo[which.min(abs(loo))], `max d (one team out)` = loo[which.max(abs(loo))],
      `jackknife lo` = lo, `jackknife hi` = hi, `jackknife beyond 0.5` = (lo > KEY | hi < -KEY),
      verdict = if (length(fails)) paste("falls below 0.5 without", paste(fails, collapse = ", ")) else "holds",
      check.names = FALSE)
  }
}
TR <- do.call(rbind, rows)
write_exact(TR, file.path(RES, "team_robustness.csv"))

L <- c("Team robustness (team_robustness.R; d with effectsize; values unrounded, printed to 2 decimals).",
       "Leave one team out: d without each of the 7 research teams. Team jackknife: d +/- t(0.975, 6) x SE.",
       "\"*\" = the jackknife interval is wholly beyond 0.5.", "")
for (cmp in unique(TR$comparison)) {
  s <- TR[TR$comparison == cmp, ]; s <- s[order(-abs(s$d)), ]
  L <- c(L, sprintf("%s: %d key features; %d stay key without every single team; %d have a team-jackknife interval wholly beyond 0.5",
                    cmp, nrow(s), sum(s$verdict == "holds"), sum(s$`jackknife beyond 0.5`)),
         sprintf("  %-16s d %+.2f  one team out %+.2f .. %+.2f  jackknife [%+.2f, %+.2f]%s  %s", s$feature, s$d,
                 s$`min d (one team out)`, s$`max d (one team out)`, s$`jackknife lo`, s$`jackknife hi`,
                 ifelse(s$`jackknife beyond 0.5`, " *", "  "), s$verdict), "")
}
writeLines(L, file.path(RES, "team_robustness.txt")); cat(L[seq_len(min(5, length(L)))], sep = "\n")
