# Tests of the R side of the analysis (2026-12-02): the packages do what the scripts assume.
# Run from the corpus root:  Rscript -e "testthat::test_file('tests/test_stats.R')"
suppressMessages({ library(testthat); library(effectsize); library(effsize); library(irr); library(survey); library(boot) })

set.seed(1)
x <- rnorm(40); y <- rnorm(70, 0.6, 2)

test_that("effectsize gives the chapter's d (unpooled SD) and lsr's default (pooled SD)", {
  unweighted <- (mean(y) - mean(x)) / sqrt((var(x) + var(y)) / 2)
  weighted <- (mean(y) - mean(x)) / sqrt((39 * var(x) + 69 * var(y)) / 108)
  expect_equal(cohens_d(y, x, pooled_sd = FALSE, ci = NULL)$Cohens_d, unweighted, tolerance = 1e-10)
  expect_equal(cohens_d(y, x, pooled_sd = TRUE, ci = NULL)$Cohens_d, weighted, tolerance = 1e-10)
})

test_that("effectsize treats a variable with two values as numbers, not groups", {
  a <- c(0, 0, 1, 0, 1, 0); b <- c(1, 1, 0, 1, 1, 1, 1)
  manual <- (mean(a) - mean(b)) / sqrt((var(a) + var(b)) / 2)
  expect_equal(suppressWarnings(cohens_d(a, b, pooled_sd = FALSE, ci = NULL)$Cohens_d), manual, tolerance = 1e-10)
})

test_that("effsize's Cliff's delta equals the brute-force definition", {
  a <- sample(0:5, 50, TRUE); b <- sample(1:6, 60, TRUE)
  brute <- mean(outer(b, a, function(u, v) sign(u - v)))
  expect_equal(unname(cliff.delta(b, a)$estimate), brute, tolerance = 1e-10)
})

test_that("irr's kappa matches a hand calculation", {
  # 50 items: 20 both A, 15 both B, 5 A/B, 10 B/A -> po 0.70, pe 0.50, kappa 0.40
  r1 <- c(rep("A", 20), rep("B", 15), rep("A", 5), rep("B", 10))
  r2 <- c(rep("A", 20), rep("B", 15), rep("B", 5), rep("A", 10))
  expect_equal(kappa2(cbind(r1, r2))$value, 0.4, tolerance = 1e-10)
})

test_that("survey's beta interval without clustering is the exact binomial interval", {
  d <- data.frame(y = c(rep(1, 39), rep(0, 11)), w = 1)
  ci <- attr(svyciprop(~y, svydesign(ids = ~1, weights = ~w, data = d), method = "beta"), "ci")
  expect_equal(unname(ci), binom.test(39, 50)$conf.int[1:2], tolerance = 0.01)
})

test_that("boot's percentile intervals are reproducible with a seed", {
  st <- function(d, i) mean(d[i])
  set.seed(2022); a <- boot.ci(boot(x, st, R = 500), type = "perc")$percent[4:5]
  set.seed(2022); b <- boot.ci(boot(x, st, R = 500), type = "perc")$percent[4:5]
  expect_identical(a, b)
})

# ---- since 2026-12-02: the R analysis itself (analysis/common.R and the outputs) -----------------------------------------
# Tests that need outputs are skipped until load_data.R and key_features.R have run.
if (!file.exists("scripts/analysis/common.R")) setwd("../..")   # testthat runs from scripts/tests/; the paths are from the project root
source("scripts/analysis/common.R")
N <- c(Anthropic = 110, SPR = 2943, MICUSP = 153, Papers = 20, DeepMind = 48, OpenAI = 62, "Anthropic 2024-25" = 55)
have <- function(...) all(file.exists(res(c(...))))

test_that("the chapter's worked example: M 11.67 (SD 5) vs 7.5 (SD 3.5) gives |d| = 0.97", {
  expect_equal(abs((7.5 - 11.67) / sqrt((5^2 + 3.5^2) / 2)), 0.97, tolerance = 0.005)
})

test_that("dfun ignores missing values and matches effectsize", {
  x <- c(1, 2, 3, NA, 7); y <- c(2, 3, 4, 5, NA, 9)
  expect_equal(dfun(x, y), dfun(na.omit(x), na.omit(y)))
  expect_equal(dfun(x, y), suppressWarnings(cohens_d(na.omit(y), na.omit(x), pooled_sd = FALSE, ci = NULL)$Cohens_d), tolerance = 1e-12)
})

test_that("CR2 with every text its own cluster has Welch's standard error, not Welch's df (so ci_d uses CR2 throughout)", {
  set.seed(4); x <- rnorm(80, 0, 1); y <- rnorm(30, 0.7, 2)
  v <- c(x, y); g <- rep(0:1, c(80, 30))
  cs <- conf_int(lm(v ~ g), vcov = "CR2", cluster = seq_along(v), test = "Satterthwaite", coefs = "g")
  w <- t.test(y, x)
  expect_equal(cs$SE, unname(w$stderr), tolerance = 1e-10)
  # conf_int() names this column "df" (an earlier version of this test read cs$df_Satt, which is NULL, so it passed vacuously)
  expect_true(is.numeric(cs$df) && is.finite(cs$df))
  expect_gt(abs(cs$df - unname(w$parameter)), 1)
  ci <- ci_d(x, y)
  expect_equal(ci$method, "clubSandwich CR2")
  expect_equal(c(ci$lo, ci$hi), c(cs$CI_L, cs$CI_U) / sqrt((var(x) + var(y)) / 2), tolerance = 1e-12)
})

test_that("ci_d's cached df gives exactly conf_int()'s interval (same design, new feature values)", {
  set.seed(9); tm <- rep(letters[1:7], each = 10)
  for (k in 1:3) {                                     # first call fills the cache, later ones reuse its df
    x <- rnorm(200, 0, 1 + k); y <- rnorm(70, k / 2) + rep(rnorm(7, 0, 0.3), each = 10)
    v <- c(x, y); g <- rep(0:1, c(200, 70)); cl <- c(paste0("r", 1:200), paste0("c:", tm))
    full <- conf_int(lm(v ~ g), vcov = "CR2", cluster = cl, test = "Satterthwaite", coefs = "g")
    ci <- ci_d(x, y, NULL, tm)
    expect_identical(c(ci$lo, ci$hi), c(full$CI_L, full$CI_U) / sqrt((var(x) + var(y)) / 2))
    # the standard error (on d's scale) and df that the multiplicity check uses are conf_int()'s too
    expect_equal(c(ci$se, ci$df), c(full$SE / sqrt((var(x) + var(y)) / 2), full$df), tolerance = 1e-12)
  }
})

test_that("multiplicity: 'interval beyond 0.5' is the one-sided p < 0.025 that key_features.R Holm-adjusts", {
  set.seed(12); tm <- rep(letters[1:7], each = 10); agree <- logical(0)
  for (k in 1:40) {                                    # effects around the cut-off, both directions
    s <- sample(c(-1, 1), 1); x <- rnorm(120); y <- rnorm(70, s * runif(1, 0.2, 1.4)) + rep(rnorm(7, 0, 0.2), each = 10)
    ci <- ci_d(x, y, NULL, tm); d <- dfun(x, y)
    p <- pt((abs(d) - KEY) / ci$se, ci$df, lower.tail = FALSE)
    agree <- c(agree, (ci$lo > KEY | ci$hi < -KEY) == (p < 0.025))
  }
  expect_true(all(agree))
  # Holm never turns a p-value that fails into one that passes, and with one test it changes nothing
  pv <- c(0.001, 0.01, 0.02, 0.03, NA); ph <- p.adjust(pv, "holm")
  expect_true(all(ph >= pv, na.rm = TRUE)); expect_equal(p.adjust(0.02, "holm"), 0.02)
  expect_equal(ph[1:4], c(0.004, 0.03, 0.04, 0.04))   # by hand: sorted p x (4, 3, 2, 1), then the running maximum
})

test_that("ci_d uses clubSandwich when a corpus has teams, and the robust mark needs all three conditions", {
  set.seed(5); x <- rnorm(60); y <- rnorm(70, 1.2) + rep(rnorm(7, 0, 0.3), each = 10); tm <- rep(letters[1:7], each = 10)
  ci <- ci_d(x, y, NULL, tm)
  expect_equal(ci$method, "clubSandwich CR2")
  expect_true(ci$lo < dfun(x, y) && dfun(x, y) < ci$hi)
  expect_true(robust(0.9, 0.6, 1.2, 0.4)); expect_false(robust(0.9, 0.4, 1.2, 0.4))
  expect_false(robust(0.9, 0.6, 1.2, 0.3)); expect_false(robust(0.9, 0.6, 1.2, -0.4)); expect_false(robust(0.45, 0.6, 1.2, 0.4))
  expect_equal(mark(c(0.3, 0.9, 0.9), c(0, 0.6, 0.2), c(0.5, 1.2, 1.5), c(0.1, 0.4, 0.4)), c("", "*", "~"))
})

test_that("decision rules at their boundaries: key needs |d| > 0.5; robust needs the interval beyond 0.5 and |delta| >= 0.33", {
  expect_false(key_in(0.5, 1)); expect_true(key_in(0.5000001, 1)); expect_false(key_in(-0.6, 1)); expect_false(key_in(NA, 1))
  expect_true(robust(0.9, 0.5000001, 1.2, 0.33)); expect_false(robust(0.9, 0.5, 1.2, 0.4))
  expect_false(robust(0.9, 0.6, 1.2, 0.3299999)); expect_false(robust(0.9, NA, NA, 0.4))
  expect_true(robust(-0.9, -1.2, -0.5000001, -0.33)); expect_false(robust(-0.9, -1.2, -0.5, -0.4))
  expect_equal(mark(c(NA, 0.5, -0.7), c(NA, 0.1, -1.0), c(NA, 0.9, -0.6), c(NA, 0.5, -0.5)), c("", "", "*"))
})

test_that("CR2 standard error recomputed by hand (Bell & McCaffrey's adjustment), independently of clubSandwich's code", {
  set.seed(11); tm <- rep(letters[1:7], c(5, 9, 14, 14, 20, 20, 28))
  x <- rnorm(150); y <- rnorm(110, 0.8) + rnorm(7, 0, 0.4)[match(tm, letters)]
  v <- c(x, y); g <- rep(0:1, c(150, 110)); cl <- c(paste0("r", 1:150), tm)
  X <- cbind(1, g); B <- solve(crossprod(X)); e <- drop(v - X %*% B %*% crossprod(X, v)); meat <- matrix(0, 2, 2)
  for (j in unique(cl)) { i <- which(cl == j); Xj <- X[i, , drop = FALSE]
    ev <- eigen(diag(length(i)) - Xj %*% B %*% t(Xj), symmetric = TRUE)      # A_j = (I - H_jj)^(-1/2)
    Aj <- ev$vectors %*% diag(1 / sqrt(ev$values), length(i)) %*% t(ev$vectors)
    u <- t(Xj) %*% Aj %*% e[i]; meat <- meat + u %*% t(u) }
  se_hand <- sqrt((B %*% meat %*% B)[2, 2])
  expect_equal(sqrt(diag(as.matrix(vcovCR(lm(v ~ g), cluster = cl, type = "CR2"))))[[2]], se_hand, tolerance = 1e-10)
})

test_that("write_exact round-trips every value (nothing is rounded between steps)", {
  set.seed(6); x <- c(rnorm(500) * 10^sample(-5:5, 500, TRUE), 0.1, 1/3, NA)
  f <- tempfile(fileext = ".csv"); write_exact(data.frame(id = seq_along(x), x = x), f)
  expect_identical(read.csv(f)$x, x)
})

test_that("the team jackknife critical value is t(0.975, 6)", { expect_equal(qt(0.975, 6), 2.446911851, tolerance = 1e-9) })

test_that("announcements.csv codes every AI-lab text once", {
  a <- read_res("announcements.csv")
  expect_equal(as.vector(table(a$corpus)[c("Anthropic", "DeepMind", "OpenAI")]), c(110, 48, 62))
  expect_true(all(a$announcement %in% c("yes", "no"))); expect_false(any(duplicated(a[c("corpus", "text")])))
})

test_that("per-text data: every text once, MAT's values unchanged, TTR only for texts of 400+ tokens", {
  skip_if_not(have("per_text_features.csv", "per_text_dimensions.csv"))
  p <- read_pt("per_text_features.csv"); dm <- read_pt("per_text_dimensions.csv")
  expect_equal(as.vector(table(p$corpus)[names(N)]), unname(N))
  expect_false(any(duplicated(p[c("corpus", "Filename")])))
  # read one MAT table directly and compare
  st <- read.csv(Sys.glob(file.path(CORPUS[["micusp"]], "MAT_*/Statistics/Statistics_*.csv")), check.names = FALSE, colClasses = c(Filename = "character"))
  m <- p[p$corpus == "MICUSP", ]; st <- st[match(m$Filename, st$Filename), ]
  expect_equal(m$VPRT, st$VPRT); expect_equal(m$`[PASS]`, st$`[PASS]`)
  tok <- dm$Tokens[match(paste(p$corpus, p$Filename), paste(dm$corpus, dm$Filename))]
  expect_true(all(is.na(p$TTR[tok < 400]))); expect_true(all(!is.na(p$TTR[tok >= 400 & p$corpus %in% names(N)])))
  expect_true(all(!is.na(p$team[p$corpus == "Anthropic"]))); expect_equal(length(unique(p$team[p$corpus == "Anthropic"])), 7)
})

test_that("parity with the chapter's package: every d equals lsr::cohensD (unequal = the chapter's formula; pooled = lsr's default)", {
  skip_if_not(have("per_text_features.csv", "all_features.csv"))
  p <- read_pt("per_text_features.csv"); a <- read_res("all_features.csv"); rownames(a) <- a$feature
  worst <- c(unequal = 0, pooled = 0)
  for (pr in PAIRS) { col <- paste("d", pr[2], "vs", pr[1])
    for (f in a$feature) {
      x <- na.omit(p[p$corpus == pr[1], f]); y <- na.omit(p[p$corpus == pr[2], f])
      if (length(x) < 2 || length(y) < 2 || (sd(x) == 0 && sd(y) == 0)) next
      # lsr::cohensD returns |d|; the sign is the direction of the mean difference
      s <- sign(mean(y) - mean(x))
      worst["unequal"] <- max(worst["unequal"], abs(s * lsr::cohensD(y, x, method = "unequal") - a[f, col]))
      worst["pooled"] <- max(worst["pooled"], abs(s * lsr::cohensD(y, x, method = "pooled") - a[f, paste(col, "(size-weighted SD)")]))
    }
  }
  expect_lt(worst[["unequal"]], 1e-12); expect_lt(worst[["pooled"]], 1e-12)
})

test_that("all_features.csv: exact d from the per-text data, intervals by the rule, marks from exact values", {
  skip_if_not(have("per_text_features.csv", "all_features.csv", "key_features.txt"))
  p <- read_pt("per_text_features.csv"); a <- read_res("all_features.csv"); rownames(a) <- a$feature
  worst <- 0
  for (pr in PAIRS) { col <- paste("d", pr[2], "vs", pr[1])
    for (f in sample(a$feature, 15)) {
      e <- dfun(p[p$corpus == pr[1], f], p[p$corpus == pr[2], f]); if (is.finite(e)) worst <- max(worst, abs(e - a[f, col])) }
    meth <- unique(na.omit(a[[paste(col, "CI method")]]))
    expect_equal(meth, "clubSandwich CR2", label = col)
  }
  expect_lt(worst, 1e-12)
  txt <- readLines(res("key_features.txt"))
  for (pr in PAIRS) { col <- paste("d", pr[2], "vs", pr[1])
    s <- which(startsWith(txt, paste0("=== ", pr[2], " vs ", pr[1], ":")))
    e <- s + which(startsWith(txt[(s + 1):length(txt)], "  check"))[1]      # each block ends with its check line
    lines <- if (e > s + 1) txt[(s + 1):(e - 1)] else character()
    listed <- sub("^  (\\S+)\\s.*$", "\\1", lines); mk <- sub("^.*\\] ([*~]).*$", "\\1", lines)
    tf <- setdiff(a$feature, c("MATTR400", "MATTR100", "MTLD"))
    expect_setequal(listed, tf[!is.na(a[tf, col]) & abs(a[tf, col]) > KEY])
    expect_equal(mk == "*", robust(a[listed, col], a[listed, paste(col, "CI low")], a[listed, paste(col, "CI high")],
                                   a[listed, paste("delta", pr[2], "vs", pr[1])]), label = col)
  }
})
