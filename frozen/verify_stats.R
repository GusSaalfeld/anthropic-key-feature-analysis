# Independent check of key_features.py's statistics with established R packages (step 3, 2026-12-02).
#
# Input:  key feature results/per_text_features.csv (export_per_text.py: the same per-text data key_features.py uses)
#         key feature results/all_features.csv       (key_features.py's results)
# Checks, for every feature and every comparison in all_features.csv:
#   d, the chapter's printed formula  lsr::cohensD(method = "unequal")  (the chapter names the lsr package)
#   d, size-weighted SD               lsr::cohensD(method = "pooled")   (lsr's default)
#   both d versions again             effectsize::cohens_d(pooled_sd = FALSE / TRUE) (Ben-Shachar, Ludecke &
#                                     Makowski 2020, JOSS), a second, independent implementation
#   Cliff's delta                     effsize::cliff.delta
#   95% bootstrap interval            boot::boot + boot.ci(type = "perc"), press releases vs student reports only:
#                                     both corpora resampled independently (strata), 2,000 resamples. Python's
#                                     intervals use other random draws, so they should agree closely, not exactly.
# The team-clustered bootstrap and the team jackknife are custom resampling schemes in any language; they are not
# re-implemented here.
# Output: key feature results/verify_stats.txt.   Run from the corpus root: Rscript verify_stats.R

.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
suppressMessages({ library(lsr); library(effsize); library(effectsize); library(boot) })
res <- "key feature results"
pt <- read.csv(file.path(res, "per_text_features.csv"), check.names = FALSE, stringsAsFactors = FALSE)
af <- read.csv(file.path(res, "all_features.csv"), check.names = FALSE, fileEncoding = "UTF-8-BOM")
rownames(af) <- af$feature

dcols <- grep("^d .+ vs .+$", names(af), value = TRUE)
dcols <- dcols[!grepl("CI|size-weighted", dcols)]
pairs <- data.frame(comp = sub("^d (.+) vs (.+)$", "\\1", dcols), ref = sub("^d (.+) vs (.+)$", "\\2", dcols))

out <- character(); say <- function(...) out <<- c(out, paste0(...))
say("Independent check of key_features.py with R ", R.version$major, ".", R.version$minor, ": lsr ",
    as.character(packageVersion("lsr")), ", effectsize ", as.character(packageVersion("effectsize")), ", effsize ",
    as.character(packageVersion("effsize")), ", boot ", as.character(packageVersion("boot")))
say("all_features.csv is unrounded (since 2026-12-02), so values are compared exactly (tolerance 1e-9).")

worst <- c(d = 0, w = 0, delta = 0, ed = 0, ew = 0); bad <- character(); n <- 0
for (k in seq_len(nrow(pairs))) {
  comp <- pairs$comp[k]; ref <- pairs$ref[k]
  for (f in af$feature) {
    x <- na.omit(pt[pt$corpus == ref, f]); y <- na.omit(pt[pt$corpus == comp, f])
    if (length(x) < 2 || length(y) < 2 || (sd(x) == 0 && sd(y) == 0)) next
    s <- sign(mean(y) - mean(x))
    r <- c(d = s * cohensD(x, y, method = "unequal"), w = s * cohensD(x, y, method = "pooled"),
           delta = unname(cliff.delta(y, x)$estimate),
           ed = effectsize::cohens_d(y, x, pooled_sd = FALSE, ci = NULL)$Cohens_d,
           ew = effectsize::cohens_d(y, x, pooled_sd = TRUE, ci = NULL)$Cohens_d)
    py <- c(d = af[f, paste0("d ", comp, " vs ", ref)],
            w = af[f, paste0("d ", comp, " vs ", ref, " (size-weighted SD)")],
            delta = af[f, paste0("delta ", comp, " vs ", ref)])
    py <- c(py, ed = py[["d"]], ew = py[["w"]])
    diff <- abs(r - py)
    worst <- pmax(worst, diff, na.rm = TRUE); n <- n + 1
    if (any(diff > 1e-9, na.rm = TRUE))
      bad <- c(bad, sprintf("  %s vs %s, %s: R d %.3f / %.3f, delta %.3f | Python %.2f / %.2f, %.2f",
                            comp, ref, f, r["d"], r["w"], r["delta"], py["d"], py["w"], py["delta"]))
  }
}
say(sprintf("\n1. EFFECT SIZES: %d feature-comparisons (%d comparisons x up to %d measures)", n, nrow(pairs), nrow(af)))
say(sprintf("   largest difference: d %.1e (lsr) / %.1e (effectsize), size-weighted d %.1e / %.1e, Cliff's delta %.1e (effsize)",
            worst["d"], worst["ed"], worst["w"], worst["ew"], worst["delta"]))
say(if (length(bad)) c("   differences above 1e-9:", bad) else "   no difference above 1e-9")

set.seed(2022)
x0 <- pt[pt$corpus == "MICUSP", ]; y0 <- pt[pt$corpus == "SPR", ]
bw <- 0; bmax <- ""; nb <- 0
for (f in af$feature) {
  x <- na.omit(x0[[f]]); y <- na.omit(y0[[f]])
  if (sd(x) == 0 && sd(y) == 0) next
  dat <- data.frame(v = c(x, y), g = rep(1:2, c(length(x), length(y))))
  st <- function(d, i) { d <- d[i, ]; a <- d$v[d$g == 1]; b <- d$v[d$g == 2]
                         (mean(b) - mean(a)) / sqrt((var(a) + var(b)) / 2) }
  b <- boot(dat, st, R = 2000, strata = dat$g)
  ci <- boot.ci(b, type = "perc")$percent[4:5]
  py <- c(af[f, "d SPR vs MICUSP CI low (own bootstrap)"], af[f, "d SPR vs MICUSP CI high (own bootstrap)"])
  dd <- max(abs(ci - py)); nb <- nb + 1
  if (dd > bw) { bw <- dd; bmax <- sprintf("%s: R [%+.2f, %+.2f], Python [%+.2f, %+.2f]", f, ci[1], ci[2], py[1], py[2]) }
}
say(sprintf("\n2. BOOTSTRAP INTERVALS, press releases vs student reports: %d features", nb))
say(sprintf("   largest difference between R's and Python's interval ends: %.2f (%s)", bw, bmax))
say("   (different random draws: differences of a few hundredths are expected)")

writeLines(out, file.path(res, "verify_stats.txt"))
cat(out, sep = "\n")
