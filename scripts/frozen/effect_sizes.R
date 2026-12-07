# Effect sizes and their 95% intervals with established R packages (2026-12-02), from the per-text data
# (export_per_text.py -> key feature results/per_text_features.csv).
#   d (the chapter's printed formula)   effectsize::cohens_d(pooled_sd = FALSE)   (Ben-Shachar et al. 2020)
#   d (size-weighted SD, lsr's default) effectsize::cohens_d(pooled_sd = TRUE)
#   Cliff's delta                       effsize::cliff.delta                      (Torchiano)
#   95% interval, every comparison      clubSandwich (Pustejovsky & Tipton 2018): a cluster-robust interval for the
#     difference in means with the CR2 small-sample correction and Satterthwaite degrees of freedom. Model:
#     feature ~ corpus. Clusters: an Anthropic corpus's research teams (7); every other text is its own cluster, so
#     for comparisons without teams this is the HC2 heteroskedasticity-robust (Welch-type) interval. The interval
#     for the mean difference is divided by d's denominator, which is treated as fixed (an approximation).
# One rule for all comparisons since 2026-12-02 (check E made the method, the author's decision): before, the
# comparisons with Anthropic used this interval and the others a percentile bootstrap, with a team bootstrap kept
# as a sensitivity check. A feature where clubSandwich fails has no interval and is flagged.
# Input: per_text_features.csv only. Output: effect_sizes_R.csv and effect_sizes_R.txt.  Run: Rscript effect_sizes.R
# Not covered: the paired article-vs-own-paper analysis (key_features.R) and the team jackknife (team_robustness.R).

.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
suppressMessages({ library(effectsize); library(effsize); library(clubSandwich) })
res <- "key feature results"
pt <- read.csv(file.path(res, "per_text_features.csv"), check.names = FALSE, stringsAsFactors = FALSE)
feats <- setdiff(names(pt), c("corpus", "team", "Filename"))
pairs <- list(c("MICUSP", "SPR"), c("SPR", "Anthropic"), c("MICUSP", "Anthropic"), c("Papers", "Anthropic"),
              c("MICUSP", "Papers"), c("SPR", "Papers"), c("DeepMind", "Anthropic"), c("SPR", "DeepMind"),
              c("MICUSP", "DeepMind"), c("OpenAI", "Anthropic"), c("SPR", "OpenAI"), c("MICUSP", "OpenAI"),
              c("DeepMind", "OpenAI"), c("Anthropic 2024-25", "Anthropic"))          # (reference, comparison)
teamed <- c("Anthropic", "Anthropic 2024-25")

rows <- list()
for (p in pairs) {
  ref <- p[1]; comp <- p[2]; lab <- paste0(comp, " vs ", ref)
  R <- pt[pt$corpus == ref, ]; C <- pt[pt$corpus == comp, ]
  if (!nrow(R) || !nrow(C)) stop("no texts for ", lab)
  out <- data.frame(comparison = lab, feature = feats, d = NA_real_, d_weighted = NA_real_, delta = NA_real_,
                    lo = NA_real_, hi = NA_real_, method = NA_character_)
  for (j in seq_along(feats)) {
    f <- feats[j]; x <- R[[f]]; y <- C[[f]]; x <- x[!is.na(x)]; y <- y[!is.na(y)]
    if (length(x) < 2 || length(y) < 2 || (sd(x) == 0 && sd(y) == 0)) next
    out$d[j] <- suppressWarnings(effectsize::cohens_d(y, x, pooled_sd = FALSE, ci = NULL)$Cohens_d)
    out$d_weighted[j] <- suppressWarnings(effectsize::cohens_d(y, x, pooled_sd = TRUE, ci = NULL)$Cohens_d)
    out$delta[j] <- unname(effsize::cliff.delta(y, x)$estimate)
  }
  {                                                      # 95% intervals: clubSandwich CR2
    cl <- c(ifelse(R$corpus %in% teamed, paste(R$corpus, R$team), paste0("t", seq_len(nrow(R)))),
            ifelse(C$corpus %in% teamed, paste(C$corpus, C$team), paste0("c", seq_len(nrow(C)))))
    g <- rep(0:1, c(nrow(R), nrow(C)))
    for (j in seq_along(feats)) {
      if (is.na(out$d[j])) next
      v <- c(R[[feats[j]]], C[[feats[j]]]); ok <- !is.na(v)
      ci <- tryCatch({
        m <- lm(v ~ g, data = data.frame(v = v[ok], g = g[ok]))
        conf_int(m, vcov = "CR2", cluster = cl[ok], test = "Satterthwaite", coefs = "g")
      }, error = function(e) NULL)
      if (is.null(ci) || !is.finite(ci$CI_L)) { out$method[j] <- "clubSandwich failed"; next }
      den <- sqrt((var(v[ok & g == 0]) + var(v[ok & g == 1])) / 2)
      out$lo[j] <- ci$CI_L / den; out$hi[j] <- ci$CI_U / den; out$method[j] <- "clubSandwich CR2"
    }
  }
  rows[[lab]] <- out
  cat(lab, "
")
}
E <- do.call(rbind, rows)
write.csv(E, file.path(res, "effect_sizes_R.csv"), row.names = FALSE, fileEncoding = "UTF-8")
L <- c(sprintf("Effect sizes with R %s.%s: effectsize %s, effsize %s, clubSandwich %s", R.version$major,
               R.version$minor, packageVersion("effectsize"), packageVersion("effsize"), packageVersion("clubSandwich")),
       sprintf("%d feature-comparisons; intervals: %s", sum(!is.na(E$d)),
               paste(names(table(E$method)), table(E$method), sep = " ", collapse = ", ")),
       "Clusters: Anthropic research teams; every other text its own cluster.")
writeLines(L, file.path(res, "effect_sizes_R.txt")); cat(L, sep = "
")
