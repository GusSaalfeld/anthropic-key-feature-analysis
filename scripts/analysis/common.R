# Shared definitions of the analysis (2026-12-02). Every analysis script starts with source("scripts/analysis/common.R").
# Packages: the project library that renv sets up (.Rprofile, renv.lock), or the Docker image's library.
suppressMessages({ library(effectsize); library(effsize); library(clubSandwich) })

source("scripts/analysis/paths.R")   # where every file lives: CORPUS, DATA, res()
EARLIER <- CORPUS[["earlier"]]       # the earlier year, 27 Nov 2024 - 26 Nov 2025
MFTE_OUT <- CORPUS[["mfte"]]
TEAMS <- c("alignment", "economics", "frontier red team", "interpretability", "societal impacts", "science", "engineering")
TEAMED <- c("Anthropic", "Anthropic 2024-25", "Anthropic (Trafilatura)", "Anthropic (re-prepared)")
KEY <- 0.5          # key feature: |d| > 0.5 (the chapter's cut-off)
DELTA <- 0.33       # robust: |Cliff's delta| >= 0.33 (Romano et al. 2006, "medium")

# The corpora of the main analysis (this order is the column order of the outputs) and their comparisons:
# (reference, comparison); positive d = more in the comparison corpus
CORPORA <- c("Anthropic", "SPR", "MICUSP", "Papers", "DeepMind", "OpenAI", "Anthropic 2024-25")
PAIRS <- list(c("MICUSP", "SPR"), c("SPR", "Anthropic"), c("MICUSP", "Anthropic"), c("Papers", "Anthropic"),
              c("MICUSP", "Papers"), c("SPR", "Papers"), c("DeepMind", "Anthropic"), c("SPR", "DeepMind"),
              c("MICUSP", "DeepMind"), c("OpenAI", "Anthropic"), c("SPR", "OpenAI"), c("MICUSP", "OpenAI"),
              c("DeepMind", "OpenAI"), c("Anthropic 2024-25", "Anthropic"))
DIM_LABELS <- c("Involved vs informational", "Narrative", "Explicit reference", "Overt persuasion", "Abstract information",
                "On-line elaboration")                                       # Biber's (1988) six dimensions

# Cohen's d as the chapter writes it: (M2 - M1) / sqrt((SD1^2 + SD2^2) / 2); 1 = reference, 2 = comparison
dfun <- function(x, y) { x <- x[!is.na(x)]; y <- y[!is.na(y)]; (mean(y) - mean(x)) / sqrt((var(x) + var(y)) / 2) }

# The decision rules, vectorised; a missing value always counts as "no"
key_in <- function(d, s) !is.na(d) & abs(d) > KEY & sign(d) == s          # key in direction s (+1 / -1)
robust <- function(d, lo, hi, delta) {      # key, the 95% interval wholly beyond the cut-off, delta medium, same sign
  !is.na(d) & !is.na(lo) & abs(d) > KEY & (lo > KEY | hi < -KEY) & abs(delta) >= DELTA & sign(delta) == sign(d)
}
mark <- function(d, lo, hi, delta) ifelse(is.na(d) | abs(d) <= KEY, "", ifelse(robust(d, lo, hi, delta), "*", "~"))
# Multiple comparisons (2026-12-03): Holm's (1979) correction over one comparison's family of features. "Robust" is a
# one-sided test that d lies beyond 0.5 (lo > 0.5 <=> p < 0.025), so it can be Holm-adjusted; the weaker claim "d differs
# from zero" is tested two-sided at 5%. se and df are ci_d()'s (d's scale, Satterthwaite df).
holm_check <- function(d, se, df, delta) {
  p <- pt((abs(d) - KEY) / se, df, lower.tail = FALSE); p0 <- 2 * pt(abs(d) / se, df, lower.tail = FALSE)
  ph <- p.adjust(p, "holm"); p0h <- p.adjust(p0, "holm"); key <- !is.na(d) & abs(d) > KEY
  data.frame(p = p, `p Holm` = ph, `p (d = 0)` = p0, `p (d = 0) Holm` = p0h, key = key,
             `robust after Holm` = key & !is.na(ph) & ph < 0.025 & !is.na(delta) & abs(delta) >= DELTA & sign(delta) == sign(d),
             `key after Holm` = key & !is.na(p0h) & p0h < 0.05, check.names = FALSE)
}
FROM_MFTE <- c("vb_comm", "nn_place", "jj_time")   # main-analysis features (MAT's table) that MFTE counts

# 95% interval for d (check E, the method since 2026-12-02): a cluster-robust interval for the difference in means
# (clubSandwich CR2, Satterthwaite df; Pustejovsky & Tipton 2018), divided by d's denominator (treated as fixed).
# Clusters: the research teams of an Anthropic corpus; every other text is its own cluster. With no teams on
# either side every cluster is a single text: the standard error is then Welch's (HC2), but the Satterthwaite
# degrees of freedom are clubSandwich's, which differ slightly from Welch's in small samples (tests/test_stats.R),
# so CR2 itself is used for every comparison - one rule.
# Speed: the Satterthwaite df depends only on the design (group sizes and clusters), not on the feature's values, so
# it is computed once per design with conf_int() and reused; the interval is then conf_int()'s own arithmetic,
# estimate -/+ qt(0.975, df) x SE with SE from vcovCR(), which gives the same numbers (tests/test_stats.R).
# Returns a list (numbers kept as numbers: a character vector would round them to 15 digits): the interval, and the
# standard error on d's scale (SE / denominator) with its Satterthwaite df, which the multiplicity check uses
# (key_features.R: lo > 0.5 is the same as a one-sided p < 0.025 for "d is beyond 0.5", so p can be Holm-adjusted).
DF_CACHE <- new.env()
ci_d <- function(x, y, cx = NULL, cy = NULL) {
  okx <- !is.na(x); oky <- !is.na(y); x <- x[okx]; y <- y[oky]
  fail <- function(m) list(lo = NA_real_, hi = NA_real_, method = m, se = NA_real_, df = NA_real_)
  den <- sqrt((var(x) + var(y)) / 2)
  if (!is.finite(den) || den == 0) return(fail(NA_character_))
  cl <- c(if (is.null(cx)) paste0("r", seq_along(x)) else paste0("r:", cx[okx]),
          if (is.null(cy)) paste0("c", seq_along(y)) else paste0("c:", cy[oky]))
  g <- rep(0:1, c(length(x), length(y))); v <- c(x, y)
  # the design is fixed by the two group sizes and the team of each text (texts without teams are singletons)
  design <- paste(length(x), length(y), paste(cx[okx], collapse = ","), paste(cy[oky], collapse = ","), sep = "|")
  lohi <- tryCatch({
    fit <- lm(v ~ g)
    df <- DF_CACHE[[design]]
    if (is.null(df)) {
      ci <- conf_int(fit, vcov = "CR2", cluster = cl, test = "Satterthwaite", coefs = "g")
      if (!is.finite(ci$df)) stop("no Satterthwaite df")
      assign(design, ci$df, envir = DF_CACHE)
      c(ci$CI_L, ci$CI_U, ci$SE, ci$df)
    } else {
      se <- sqrt(diag(vcovCR(fit, cluster = cl, type = "CR2")))[["g"]]
      c(unname(coef(fit)[["g"]] + c(-1, 1) * qt(0.975, df) * se), se, df)
    }
  }, error = function(e) NULL)
  if (is.null(lohi) || !all(is.finite(lohi))) return(fail("clubSandwich failed"))
  list(lo = lohi[1] / den, hi = lohi[2] / den, method = "clubSandwich CR2", se = lohi[3] / den, df = lohi[4])
}

# Every effect size of one comparison for the given features: means, SDs, d (chapter formula, effectsize),
# d with the size-weighted SD (lsr's default), Cliff's delta (effsize) and the 95% interval
compare <- function(R, C, feats, ref, comp) {
  if (is.null(R) || is.null(C) || !nrow(R) || !nrow(C)) stop("no texts for ", comp, " vs ", ref)
  cr <- if (ref %in% TEAMED) R$team else NULL; cc <- if (comp %in% TEAMED) C$team else NULL
  rows <- lapply(feats, function(f) {
    x <- R[[f]]; y <- C[[f]]; xx <- x[!is.na(x)]; yy <- y[!is.na(y)]
    out <- data.frame(comparison = paste(comp, "vs", ref), ref = ref, comp = comp, feature = f,
                      ref_mean = mean(xx), ref_sd = sd(xx), comp_mean = mean(yy), comp_sd = sd(yy),
                      d = NA_real_, d_weighted = NA_real_, delta = NA_real_, lo = NA_real_, hi = NA_real_,
                      method = NA_character_, se = NA_real_, df = NA_real_)
    if (length(xx) < 2 || length(yy) < 2 || (sd(xx) == 0 && sd(yy) == 0)) return(out)
    out$d <- suppressWarnings(cohens_d(yy, xx, pooled_sd = FALSE, ci = NULL)$Cohens_d)
    out$d_weighted <- suppressWarnings(cohens_d(yy, xx, pooled_sd = TRUE, ci = NULL)$Cohens_d)
    # cliff.delta also computes its own interval, which is not used; when one corpus never has the feature (e.g. MFTE's
    # hashtags in Anthropic) that interval's variance goes negative and warns "NaNs produced". Only that warning is
    # muffled; the estimate is unaffected (tests/test_outputs.R checks it by brute force).
    out$delta <- withCallingHandlers(unname(cliff.delta(yy, xx)$estimate), warning = function(w)
      if (identical(conditionMessage(w), "NaNs produced")) invokeRestart("muffleWarning"))
    ci <- ci_d(x, y, cr, cc)
    out$lo <- ci$lo; out$hi <- ci$hi; out$method <- ci$method; out$se <- ci$se; out$df <- ci$df
    out
  })
  do.call(rbind, rows)
}
# one comparison's rows of compare()'s output, in the order of feats
pick <- function(E, comparison, feats) { e <- E[E$comparison == comparison, ]; e[match(feats, e$feature), ] }

# each Anthropic article and the research paper it accompanies, as two matrices with rows in the same order
paired <- function(by, cols) {
  a <- by$Anthropic; p <- by$Papers; com <- sort(intersect(a$Filename, p$Filename), method = "radix")
  list(common = com, A = as.matrix(a[match(com, a$Filename), cols]), P = as.matrix(p[match(com, p$Filename), cols]))
}
# d_av for paired texts: mean difference / average of the two SDs (comparable with the corpus-level d)
d_av <- function(x, y) colMeans(x - y, na.rm = TRUE) / sqrt((apply(x, 2, var, na.rm = TRUE) + apply(y, 2, var, na.rm = TRUE)) / 2)

# CSV files that other steps read: numbers written so that reading them back gives exactly the same value
# (shortest of 15 or 17 significant digits that round-trips), so nothing is rounded between steps
exact_chr <- function(x) {
  s <- sprintf("%.15g", x); bad <- !is.na(x) & suppressWarnings(as.numeric(s)) != x
  s[bad] <- sprintf("%.17g", x[bad]); s[is.na(x)] <- NA; s
}
write_exact <- function(df, path) {
  for (k in names(df)) if (is.double(df[[k]])) df[[k]] <- exact_chr(df[[k]])
  write.csv(df, path, row.names = FALSE, na = "", fileEncoding = "UTF-8")
}
# results (empty numeric cells read as NA; empty text cells, such as "not key" marks, stay "")
read_res <- function(name, ...) read.csv(res(name, ...), check.names = FALSE, stringsAsFactors = FALSE,
                                         fileEncoding = "UTF-8-BOM")   # read_res("validation", "T3_length_windows.csv")
# hand-made inputs in analysis/data/ (column names keep their spaces)
read_data <- function(name) read.csv(file.path(DATA, name), check.names = FALSE, stringsAsFactors = FALSE,
                                     na.strings = "", fileEncoding = "UTF-8-BOM")
# per-text tables (load_data.R): file names stay text (press-release names are numbers); no team = NA
read_pt <- function(name) read.csv(res(name), check.names = FALSE, stringsAsFactors = FALSE,
                                   colClasses = c(Filename = "character", team = "character"), na.strings = "",
                                   fileEncoding = "UTF-8-BOM")
f2 <- function(x) ifelse(is.na(x), "  NA", sprintf("%+.2f", x))
