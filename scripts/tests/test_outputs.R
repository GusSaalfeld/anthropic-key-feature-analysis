# Independent verification of every published output (2026-12-02).
# Each test recomputes the numbers from the per-text data or from the raw tagger output by its own route - its own
# formulas, brute-force Cliff's delta, direct calls to clubSandwich, its own file parsing - and does NOT use the
# functions in scripts/analysis/common.R that produced them. It also checks every check's verdicts against its written rule.
# Run from the corpus root:  Rscript -e "testthat::test_file('scripts/tests/test_outputs.R')"   (about 5 minutes)
suppressMessages({ library(testthat); library(clubSandwich) })
if (!file.exists("scripts/analysis/common.R")) setwd("../..")   # testthat runs from scripts/tests/
source("scripts/analysis/paths.R")   # where the files are (paths only: no analysis code is shared)
rd <- function(f) {
  cc <- if (grepl("^per_text", f)) c(Filename = "character", team = "character") else NA
  read.csv(res(f), check.names = FALSE, stringsAsFactors = FALSE, na.strings = c("", "NA"),
           fileEncoding = "UTF-8-BOM", colClasses = cc)
}
needed <- c("per_text_features.csv", "per_text_mfte.csv", "per_text_dimensions.csv", "all_features.csv")
skip_all <- !all(file.exists(res(needed)))
TOL <- 1e-10

# ---- this file's own definitions (deliberately not common.R's) ------------------------------------------------
d_ <- function(x, y) { x <- x[!is.na(x)]; y <- y[!is.na(y)]; (mean(y) - mean(x)) / sqrt((sd(x)^2 + sd(y)^2) / 2) }
dw_ <- function(x, y) { x <- x[!is.na(x)]; y <- y[!is.na(y)]; nx <- length(x); ny <- length(y)
  (mean(y) - mean(x)) / sqrt(((nx - 1) * var(x) + (ny - 1) * var(y)) / (nx + ny - 2)) }
delta_ <- function(x, y) { x <- x[!is.na(x)]; y <- y[!is.na(y)]; mean(sign(outer(y, x, "-"))) }   # brute force
key_ <- function(d) !is.na(d) & abs(d) > 0.5
rob_ <- function(d, lo, hi, dl) key_(d) & !is.na(lo) & (lo > 0.5 | hi < -0.5) & abs(dl) >= 0.33 & sign(dl) == sign(d)
TEAMED_ <- c("Anthropic", "Anthropic 2024-25")
PAIRS_ <- rbind(c("MICUSP", "SPR"), c("SPR", "Anthropic"), c("MICUSP", "Anthropic"), c("Papers", "Anthropic"), c("MICUSP", "Papers"),
                c("SPR", "Papers"), c("DeepMind", "Anthropic"), c("SPR", "DeepMind"), c("MICUSP", "DeepMind"), c("OpenAI", "Anthropic"),
                c("SPR", "OpenAI"), c("MICUSP", "OpenAI"), c("DeepMind", "OpenAI"), c("Anthropic 2024-25", "Anthropic"))
N_ <- c(Anthropic = 110, SPR = 2943, MICUSP = 153, Papers = 20, DeepMind = 48, OpenAI = 62, "Anthropic 2024-25" = 55,
        "Anthropic (Trafilatura)" = 110, "DeepMind (Trafilatura)" = 48, "OpenAI (Trafilatura)" = 62)
cr2_ <- function(x, y, cx, cy) {         # direct clubSandwich call, clusters built here
  okx <- !is.na(x); oky <- !is.na(y)
  v <- c(x[okx], y[oky]); g <- rep(0:1, c(sum(okx), sum(oky)))
  cl <- c(if (is.null(cx)) paste0("x", seq_len(sum(okx))) else paste0("X", cx[okx]),
          if (is.null(cy)) paste0("y", seq_len(sum(oky))) else paste0("Y", cy[oky]))
  ci <- conf_int(lm(v ~ g), vcov = "CR2", cluster = cl, test = "Satterthwaite", coefs = "g")
  c(ci$CI_L, ci$CI_U) / sqrt((var(x[okx]) + var(y[oky])) / 2)
}
if (!skip_all) {
  P <- rd("per_text_features.csv"); M <- rd("per_text_mfte.csv"); D <- rd("per_text_dimensions.csv"); Z <- rd("per_text_zscores.csv")
  A <- rd("all_features.csv"); rownames(A) <- A$feature
  feats <- setdiff(names(P), c("corpus", "team", "Filename")); tfeats <- setdiff(feats, c("MATTR400", "MATTR100", "MTLD"))
  by <- split(P, P$corpus)
}
set.seed(20261202)

# ==== 1. per-text data against the raw tagger output ===============================================================
test_that("every corpus has its texts exactly once, in every per-text table", {
  skip_if(skip_all)
  for (t in list(P, D, Z)) {
    expect_equal(as.vector(table(t$corpus)[names(N_)]), unname(N_))
    expect_false(anyDuplicated(paste(t$corpus, t$Filename)) > 0)
  }
  mt <- table(M$corpus)
  expect_equal(as.vector(mt[names(N_)]), unname(N_))
  expect_equal(as.vector(mt[c("Anthropic (re-prepared)", "SPR (re-prepared)")]), c(110, 2943))
  for (cp in names(N_)) expect_setequal(M$Filename[M$corpus == cp], P$Filename[P$corpus == cp])
  expect_setequal(M$Filename[M$corpus == "SPR (re-prepared)"], P$Filename[P$corpus == "SPR"])
})

test_that("MAT's rates in per_text_features are MAT's own numbers (Statistics files read here by line)", {
  skip_if(skip_all)
  src <- c(SPR = CORPUS[["spr"]], MICUSP = CORPUS[["micusp"]], DeepMind = CORPUS[["deepmind"]],
           OpenAI = CORPUS[["openai"]], Papers = CORPUS[["papers"]], economics = file.path(CORPUS[["anthropic"]], "economics"),
           "Anthropic 2024-25" = file.path(CORPUS[["earlier"]], "txt"))
  for (k in names(src)) {
    f <- Sys.glob(file.path(src[[k]], "MAT_*", "Statistics", "Statistics_*.csv"))
    L <- strsplit(sub("^﻿", "", readLines(f, encoding = "UTF-8", warn = FALSE)), ",", fixed = TRUE)
    head <- L[[1]]
    for (row in sample(L[-1], 5)) {
      fn <- row[1]; cp <- if (k == "economics") "Anthropic" else k
      if (!fn %in% P$Filename[P$corpus == cp]) next          # MAT's corpus-average row
      p <- P[P$corpus == cp & P$Filename == fn, ]
      for (col in intersect(head[-(1:2)], setdiff(names(P), "TTR")))
        expect_equal(p[[col]], as.numeric(row[match(col, head)]), info = paste(k, fn, col))
      tok <- as.numeric(row[2])
      if (tok >= 400) expect_equal(p$TTR, as.numeric(row[match("TTR", head)])) else expect_true(is.na(p$TTR))
    }
  }
})

test_that("TTR is present exactly for the texts of 400+ tokens, in every corpus", {
  skip_if(skip_all)
  tok <- D$Tokens[match(paste(P$corpus, P$Filename), paste(D$corpus, D$Filename))]
  expect_false(anyNA(tok))
  expect_true(all(is.na(P$TTR) == (tok < 400)))
})

test_that("counts from MAT's tagged files (nouns, 'the') recounted for random texts", {
  skip_if(skip_all)
  skip_if_not(dir.exists(file.path(CORPUS[["anthropic"]], "science/ST_science")), "MAT's tagged files are not shared (WITHHELD.md)")
  punct <- c(",", ".", ":", "``", "''", "-LRB-", "-RRB-", "$", "#", "SYM", "LS", "POS")
  dirs <- c(Anthropic = file.path(CORPUS[["anthropic"]], "science/ST_science"), SPR = file.path(CORPUS[["spr"]], "ST_eurekalert"),
            MICUSP = file.path(CORPUS[["micusp"]], "ST_micusp"), OpenAI = file.path(CORPUS[["openai"]], "ST_txt"))
  for (cp in names(dirs)) for (f in sample(list.files(dirs[[cp]], full.names = TRUE), 4)) {
    tok <- scan(f, what = "", quiet = TRUE, encoding = "UTF-8", quote = "", comment.char = ""); tok <- tok[grepl("_", tok)]
    tag <- vapply(strsplit(tok, "_"), function(p) p[length(p)], ""); w <- substr(tok, 1, nchar(tok) - nchar(tag) - 1)
    keep <- !tag %in% punct & grepl("[[:alnum:]]", w); n <- sum(keep)
    p <- P[P$corpus == cp & P$Filename == sub("^ST_(.*)\\.txt$", "\\1", basename(f)), ]
    expect_equal(nrow(p), 1)
    expect_equal(p$nn_proper, 1000 * sum(tag[keep] %in% c("NNP", "NNPS")) / n, tolerance = TOL)
    expect_equal(p$nn_common, 1000 * sum(tag[keep] %in% c("NN", "NNS")) / n, tolerance = TOL)
    expect_equal(p$all_def_art, 1000 * sum(tolower(w[keep]) == "the") / n, tolerance = TOL)
    expect_equal(p$nn_all_st, p$nn_proper + p$nn_common, tolerance = TOL)
  }
})

test_that("MFTE values: normed table x 10, derived measures, and counts from the tagged files", {
  skip_if(skip_all)
  skip_if_not(dir.exists("MFTE results/output/anthropic/MFTE_Tagged"), "MFTE's tagged files are not shared (WITHHELD.md)")
  out <- "MFTE results/output"
  for (nm in c(Anthropic = "anthropic", SPR = "spr", DeepMind = "deepmind")) {
    cp <- names(which(c(Anthropic = "anthropic", SPR = "spr", DeepMind = "deepmind") == nm))
    nt <- read.csv(file.path(out, nm, "Statistics", "counts_word-based_normed.csv"), check.names = FALSE, colClasses = c(Filename = "character"))
    nt$Filename <- sub("\\.txt$", "", nt$Filename)
    for (fn in sample(nt$Filename, 4)) {
      m <- M[M$corpus == cp & M$Filename == fn, ]; r <- nt[nt$Filename == fn, ]
      for (col in c("COMM", "VPRT", "NN", "PASSall", "MDNE")) expect_equal(m[[col]], 10 * r[[col]], tolerance = TOL)
      for (col in c("AWL", "LDE", "Words")) expect_equal(m[[col]], r[[col]], tolerance = TOL)
      expect_equal(m$MD_all, sum(m[c("MDCA", "MDCO", "MDMM", "MDNE", "MDWO", "MDWS")]), tolerance = TOL)
      expect_equal(m$NNcommon, m$NN - m$NNP, tolerance = TOL)
      expect_equal(m$VBfinite, sum(m[c("VPRT", "VBD", "VIMP", "MDCA", "MDCO", "MDMM", "MDNE", "MDWO", "MDWS")]), tolerance = TOL)
      vc <- sum(m[c("ACT", "COMM", "MENTAL", "CAUSE", "OCCUR", "EXIST", "ASPECT")]); expect_equal(m$VBclass, vc, tolerance = TOL)
      if (vc > 0) expect_equal(m$ACTshare, 100 * m$ACT / vc, tolerance = TOL)
      expect_equal(m$QUANother, m$QUAN - m$QUANeach, tolerance = TOL)
      # recount 'the' and each/every quantifiers in the tagged files (all parts of a split text)
      fs <- list.files(file.path(out, nm, "MFTE_Tagged"), full.names = TRUE)
      fs <- fs[sub("(__part[0-9]+)?\\.txt$", "", basename(fs)) == fn]
      lines <- unlist(lapply(fs, readLines, encoding = "UTF-8", warn = FALSE))
      first <- vapply(strsplit(lines, " ", fixed = TRUE), function(p) if (length(p)) p[1] else "", "")
      ok <- grepl("_", first); first <- first[ok]; rest <- lines[ok]
      w <- sub("_[^_]*$", "", first)
      expect_equal(m$the, 1000 * sum(tolower(w) == "the") / m$Words, tolerance = TOL)
      isq <- grepl("_QUAN( |$)", rest) | grepl(" QUAN( |$)", rest)
      expect_equal(m$QUANeach, 1000 * sum(isq & tolower(w) %in% c("each", "every")) / m$Words, tolerance = TOL)
    }
    th <- P[P$corpus == cp, ]; mm <- M[M$corpus == cp, ][match(th$Filename, M$Filename[M$corpus == cp]), ]
    expect_equal(th$vb_comm, mm$COMM, tolerance = TOL); expect_equal(th$nn_place, mm$NNPLACE, tolerance = TOL)
    expect_equal(th$jj_time, mm$JJTIME, tolerance = TOL)
  }
})

test_that("teams: Anthropic from its folders, 2024-25 from the manifest, Trafilatura copies the same", {
  skip_if(skip_all)
  skip_if_not(length(Sys.glob(file.path(CORPUS[["anthropic"]], "science/*.txt"))) > 0, "the texts are not shared (WITHHELD.md)")
  a <- P[P$corpus == "Anthropic", ]
  for (i in seq_len(nrow(a))) expect_true(file.exists(file.path(CORPUS[["anthropic"]], a$team[i], paste0(a$Filename[i], ".txt"))), info = a$Filename[i])
  man <- read.csv(file.path(CORPUS[["earlier"]], "reference-html/manifest.csv"), fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE)
  e <- P[P$corpus == "Anthropic 2024-25", ]
  expect_equal(e$team, tolower(man$team)[match(e$Filename, sub("\\.html$", "", man$file))])
  expect_false(anyNA(e$team))
  t <- P[P$corpus == "Anthropic (Trafilatura)", ]; expect_equal(t$team, a$team[match(t$Filename, a$Filename)])
  for (tab in list(D, Z, M)) for (cp in c("Anthropic", "Anthropic 2024-25")) expect_false(anyNA(tab$team[tab$corpus == cp]))
  expect_true(all(is.na(P$team[!P$corpus %in% c("Anthropic", "Anthropic 2024-25", "Anthropic (Trafilatura)")])))
})

test_that("lexical diversity and the chapter's combined features", {
  skip_if(skip_all)
  lx <- read.csv(res("lexical_diversity_R.csv"), check.names = FALSE, colClasses = c(Filename = "character"))
  s <- P[P$corpus == "MICUSP", ]; l <- lx[lx$folder == CORPUS[["micusp"]], ][match(s$Filename, lx$Filename[lx$folder == CORPUS[["micusp"]]]), ]
  expect_equal(s$MATTR400, l$MATTR400); expect_equal(s$MTLD, l$MTLD)
  expect_equal(P$`[PASS]+[BYPA]`, P$`[PASS]` + P$`[BYPA]`, tolerance = TOL)
  expect_equal(P$`POMD+NEMD+PRMD`, P$POMD + P$NEMD + P$PRMD, tolerance = TOL)
})

# ==== 2. key features ===============================================================================================
test_that("all_features: every mean, SD, d, size-weighted d and Cliff's delta recomputed (brute force)", {
  skip_if(skip_all)
  for (c in names(N_)[1:7]) for (f in feats) {
    x <- by[[c]][[f]]
    expect_equal(A[f, paste(c, "mean")], mean(x, na.rm = TRUE), tolerance = TOL)
    expect_equal(A[f, paste(c, "sd")], sd(x, na.rm = TRUE), tolerance = TOL)
  }
  for (i in seq_len(nrow(PAIRS_))) { r <- PAIRS_[i, 1]; c <- PAIRS_[i, 2]; col <- paste("d", c, "vs", r)
    for (f in feats) {
      x <- by[[r]][[f]]; y <- by[[c]][[f]]
      if (sd(x, na.rm = TRUE) == 0 && sd(y, na.rm = TRUE) == 0) { expect_true(is.na(A[f, col])); next }
      expect_equal(A[f, col], d_(x, y), tolerance = TOL, info = paste(col, f))
      expect_equal(A[f, paste(col, "(size-weighted SD)")], dw_(x, y), tolerance = TOL)
      expect_equal(A[f, paste("delta", c, "vs", r)], delta_(x, y), tolerance = TOL, info = paste(col, f))
    }
  }
})

test_that("intervals: 60 random feature-comparisons recomputed with a direct clubSandwich call", {
  skip_if(skip_all)
  for (k in 1:60) {
    i <- sample(nrow(PAIRS_), 1); f <- sample(feats, 1); r <- PAIRS_[i, 1]; c <- PAIRS_[i, 2]; col <- paste("d", c, "vs", r)
    if (is.na(A[f, col])) next
    ci <- cr2_(by[[r]][[f]], by[[c]][[f]], if (r %in% TEAMED_) by[[r]]$team, if (c %in% TEAMED_) by[[c]]$team)
    expect_equal(c(A[f, paste(col, "CI low")], A[f, paste(col, "CI high")]), ci, tolerance = 1e-8, info = paste(col, f))
    expect_equal(A[f, paste(col, "CI method")], "clubSandwich CR2")
  }
  # every interval present, contains d, and comes from CR2
  for (i in seq_len(nrow(PAIRS_))) { col <- paste("d", PAIRS_[i, 2], "vs", PAIRS_[i, 1]); ok <- !is.na(A[[col]])
    expect_false(anyNA(A[ok, paste(col, "CI low")]), info = col)
    expect_true(all(A[ok, paste(col, "CI low")] < A[ok, col] & A[ok, col] < A[ok, paste(col, "CI high")]), info = col) }
})

test_that("effect_sizes.csv (long) and all_features.csv (wide) agree", {
  skip_if(skip_all)
  e <- rd("effect_sizes.csv")
  expect_equal(nrow(e), nrow(PAIRS_) * length(feats))
  for (k in sample(nrow(e), 200)) { col <- paste("d", e$comparison[k])
    expect_equal(e$d[k], A[e$feature[k], col]); expect_equal(e$lo[k], A[e$feature[k], paste(col, "CI low")]) }
})

test_that("key_features.txt: printed values, marks, counts and constructs match the exact values", {
  skip_if(skip_all)
  txt <- readLines(res("key_features.txt"))
  con <- c(TTR = "lexical diversity", NN = "nouns", nn_all_st = "nouns", nn_common = "nouns", "[PASS]" = "passives", "[PASS]+[BYPA]" = "passives")
  for (i in seq_len(nrow(PAIRS_))) { r <- PAIRS_[i, 1]; c <- PAIRS_[i, 2]; col <- paste("d", c, "vs", r)
    s <- which(startsWith(txt, paste0("=== ", c, " vs ", r, ":"))); expect_length(s, 1)
    hd <- regmatches(txt[s], regexec("(\\d+) key features, (\\d+) constructs  \\(n = (\\d+) vs (\\d+)", txt[s]))[[1]]
    k <- tfeats[key_(A[tfeats, col])]
    expect_equal(as.integer(hd[2]), length(k), info = col)
    expect_equal(as.integer(hd[3]), length(unique(ifelse(k %in% names(con), con[k], k))), info = col)
    expect_equal(as.integer(hd[4:5]), unname(c(N_[c], N_[r])), info = col)
    e <- s + which(startsWith(txt[(s + 1):length(txt)], "  check"))[1]
    for (ln in if (e > s + 1) txt[(s + 1):(e - 1)] else character()) {
      m <- regmatches(ln, regexec("^  (\\S+)\\s+d = ([+-][0-9.]+) \\[([+-][0-9.]+), ([+-][0-9.]+)\\] ([*~])  delta ([+-][0-9.]+)", ln))[[1]]
      f <- m[2]; expect_true(f %in% k, info = ln)
      expect_equal(as.numeric(m[3]), round(A[f, col], 2), tolerance = 0.0051)
      expect_equal(as.numeric(m[4]), round(A[f, paste(col, "CI low")], 2), tolerance = 0.0051)
      expect_equal(m[6] == "*", rob_(A[f, col], A[f, paste(col, "CI low")], A[f, paste(col, "CI high")], A[f, paste("delta", c, "vs", r)]), info = ln)
    }
  }
})

test_that("multiplicity.csv: SE from clubSandwich, p from d, Holm by its own step-down, and the line in key_features.txt", {
  skip_if(skip_all || !file.exists(res("multiplicity.csv")))
  m <- rd("multiplicity.csv"); txt <- readLines(res("key_features.txt"))
  holm_ <- function(p) { ok <- which(!is.na(p)); o <- ok[order(p[ok])]; n <- length(o)   # Holm (1979), written out
    out <- p; out[o] <- pmin(1, cummax((n - seq_len(n) + 1) * p[o])); out }
  for (i in seq_len(nrow(PAIRS_))) { r <- PAIRS_[i, 1]; c <- PAIRS_[i, 2]; col <- paste("d", c, "vs", r)
    s <- m[m$comparison == paste(c, "vs", r), ]; rownames(s) <- s$feature
    expect_setequal(s$feature, tfeats)
    expect_equal(s$d, A[s$feature, col], tolerance = TOL, info = col)
    for (f in sample(s$feature[!is.na(s$d)], 3)) {        # SE on d's scale and df from a direct clubSandwich call
      x <- by[[r]][[f]]; y <- by[[c]][[f]]; okx <- !is.na(x); oky <- !is.na(y)
      v <- c(x[okx], y[oky]); g <- rep(0:1, c(sum(okx), sum(oky)))
      cl <- c(if (r %in% TEAMED_) paste0("X", by[[r]]$team[okx]) else paste0("x", seq_len(sum(okx))),
              if (c %in% TEAMED_) paste0("Y", by[[c]]$team[oky]) else paste0("y", seq_len(sum(oky))))
      ci <- conf_int(lm(v ~ g), vcov = "CR2", cluster = cl, test = "Satterthwaite", coefs = "g")
      expect_equal(c(s[f, "se"], s[f, "df"]), c(ci$SE / sqrt((var(x[okx]) + var(y[oky])) / 2), ci$df), tolerance = 1e-8, info = paste(col, f))
    }
    p <- pt((abs(s$d) - 0.5) / s$se, s$df, lower.tail = FALSE)
    expect_equal(s$p, p, tolerance = TOL, info = col)
    expect_equal(s[["p Holm"]], holm_(p), tolerance = TOL, info = col)
    lo <- A[s$feature, paste(col, "CI low")]; hi <- A[s$feature, paste(col, "CI high")]; ok <- !is.na(p)
    expect_equal((lo > 0.5 | hi < -0.5)[ok], (p < 0.025)[ok], info = col)    # the interval rule is this one-sided test
    rob <- rob_(s$d, lo, hi, A[s$feature, paste("delta", c, "vs", r)])
    expect_equal(s$robust, rob, info = col)
    expect_equal(s[["robust after Holm"]], rob & !is.na(s[["p Holm"]]) & s[["p Holm"]] < 0.025, info = col)
    p0 <- 2 * pt(abs(s$d) / s$se, s$df, lower.tail = FALSE)          # the weaker claim: d differs from zero
    expect_equal(s[["p (d = 0)"]], p0, tolerance = TOL, info = col)
    expect_equal(s[["p (d = 0) Holm"]], holm_(p0), tolerance = TOL, info = col)
    h <- which(startsWith(txt, paste0("=== ", c, " vs ", r, ":")))
    ln <- txt[h + which(startsWith(txt[(h + 1):length(txt)], "  multiple comparisons"))[1]]
    nums <- as.integer(regmatches(ln, regexec(paste0("Holm over the (\\d+) features\\): (\\d+) of the (\\d+) robust features stay robust, ",
                                                     "and (\\d+) of the (\\d+) key features differ from zero"), ln))[[1]][2:6])
    expect_equal(nums, c(sum(ok), sum(s[["robust after Holm"]]), sum(rob), sum(key_(s$d) & holm_(p0) < 0.05, na.rm = TRUE),
                         sum(key_(s$d))), info = col)
  }
})

test_that("the chance figure: design effects recomputed from ANOVA mean squares (aov)", {
  skip_if(skip_all)
  txt <- readLines(res("key_features.txt"))
  effn <- function(df, f) { ok <- !is.na(df[[f]]); x <- df[[f]][ok]; n <- length(x)
    if (all(is.na(df$team))) return(n)
    tm <- factor(df$team[ok]); ms <- summary(aov(x ~ tm))[[1]][["Mean Sq"]]; sz <- table(tm); k <- nlevels(tm)
    k0 <- (n - sum(sz^2) / n) / (k - 1); icc <- max(0, (ms[1] - ms[2]) / (ms[1] + (k0 - 1) * ms[2]))
    n / (1 + (sum(sz^2) / n - 1) * icc) }
  for (i in c(2, 3, 7, 14)) { r <- PAIRS_[i, 1]; c <- PAIRS_[i, 2]
    chance <- sum(vapply(tfeats, function(f) 2 * (1 - pnorm(0.5 / sqrt(1 / effn(by[[r]], f) + 1 / effn(by[[c]], f)))), 0))
    s <- txt[startsWith(txt, paste0("=== ", c, " vs ", r, ":"))]
    printed <- as.numeric(regmatches(s, regexec("about ([0-9.]+) would pass", s))[[1]][2])
    expect_equal(printed, round(chance, 1), tolerance = 0.051, info = paste(c, "vs", r))
  }
})

test_that("chapter_features: the chapter's values, MAT's d, Anthropic's position and reading", {
  skip_if(skip_all)
  ch <- rd("chapter_features.csv"); th <- read.csv(file.path(DATA, "chapter_key_features.csv"), check.names = FALSE, stringsAsFactors = FALSE)
  expect_equal(ch$`their d (SPR vs MICUSP)`, th$`their d (SPR vs MICUSP)`); expect_equal(nrow(ch), 22)
  f <- ch$`MAT feature`
  expect_equal(ch$`MAT d (SPR vs MICUSP)`, A[f, "d SPR vs MICUSP"]); expect_equal(ch$`d Anthropic vs SPR`, A[f, "d Anthropic vs SPR"])
  pos <- (A[f, "Anthropic mean"] - A[f, "MICUSP mean"]) / (A[f, "SPR mean"] - A[f, "MICUSP mean"])
  ok <- abs(ch$`MAT d (SPR vs MICUSP)`) >= 0.3
  expect_equal(ch$`Anthropic position (0 = MICUSP, 1 = SPR)`[ok], pos[ok], tolerance = TOL); expect_true(all(is.na(ch$`Anthropic position (0 = MICUSP, 1 = SPR)`[!ok])))
  expect_true(all(ch$`Anthropic reading`[!ok] == "SPR and MICUSP do not differ (MAT)"))
  ds <- ch$`d Anthropic vs SPR`; dm <- ch$`d Anthropic vs MICUSP`
  for (j in which(ok)) { rdg <- ch$`Anthropic reading`[j]
    if (abs(ds[j]) <= 0.2 && abs(dm[j]) <= 0.2) expect_equal(rdg, "like both") else if (abs(ds[j]) <= 0.2) expect_equal(rdg, "like SPR")
    else if (abs(dm[j]) <= 0.2) expect_equal(rdg, "like MICUSP") else if (sign(ds[j]) != sign(dm[j])) expect_match(rdg, "^between")
    else expect_match(rdg, "^beyond") }
})

test_that("paired article vs own paper: d_av, d_z and pair counts", {
  skip_if(skip_all)
  pa <- rd("paired_article_vs_paper.csv"); a <- by$Anthropic; p <- by$Papers; com <- intersect(a$Filename, p$Filename)
  expect_equal(length(com), 20); expect_true(all(pa$pairs == 20))
  for (f in sample(pa$feature, 25)) { x <- a[[f]][match(com, a$Filename)]; y <- p[[f]][match(com, p$Filename)]; df <- x - y
    r <- pa[pa$feature == f, ]
    expect_equal(r$d_av, mean(df, na.rm = TRUE) / sqrt((var(x, na.rm = TRUE) + var(y, na.rm = TRUE)) / 2), tolerance = TOL, info = f)
    expect_equal(r$d_z, mean(df, na.rm = TRUE) / sd(df, na.rm = TRUE), tolerance = TOL)
    expect_equal(r$`pairs article higher`, sum(df > 0, na.rm = TRUE))
    if (!is.na(r$d_av) && sd(df, na.rm = TRUE) > 0) expect_true(r$`d_av CI low` <= r$d_av && r$d_av <= r$`d_av CI high`, info = f) }
})

# ==== 3. second tagger, dimensions ==================================================================================
test_that("mfte_all_features: d, intervals' marks and paired d recomputed", {
  skip_if(skip_all)
  mf <- rd("mfte_all_features.csv"); rownames(mf) <- mf$feature; bm <- split(M, M$corpus)
  mp <- rbind(c("MICUSP", "SPR"), c("SPR", "Anthropic"), c("MICUSP", "Anthropic"), c("Papers", "Anthropic"), c("DeepMind", "Anthropic"),
              c("OpenAI", "Anthropic"), c("Anthropic 2024-25", "Anthropic"))
  expect_false("TTR" %in% mf$feature)                            # MFTE's TTR is not used (2026-12-02)
  for (i in seq_len(nrow(mp))) { r <- mp[i, 1]; c <- mp[i, 2]; t <- paste(c, "vs", r)
    for (f in mf$feature) { x <- bm[[r]][[f]]; y <- bm[[c]][[f]]
      if (sd(x, na.rm = TRUE) == 0 && sd(y, na.rm = TRUE) == 0) next
      expect_equal(mf[f, paste("d", t)], d_(x, y), tolerance = TOL, info = paste(t, f))
      mk <- ifelse(is.na(mf[f, paste("key", t)]), "", mf[f, paste("key", t)])
      expect_equal(mk == "*", rob_(mf[f, paste("d", t)], mf[f, paste("lo", t)], mf[f, paste("hi", t)], mf[f, paste("delta", t)]), info = paste(t, f))
      expect_equal(mk == "", !key_(mf[f, paste("d", t)])) } }
  for (k in 1:15) { i <- sample(nrow(mp), 1); f <- sample(mf$feature, 1); r <- mp[i, 1]; c <- mp[i, 2]; t <- paste(c, "vs", r)
    if (is.na(mf[f, paste("d", t)])) next
    ci <- cr2_(bm[[r]][[f]], bm[[c]][[f]], if (r %in% TEAMED_) bm[[r]]$team, if (c %in% TEAMED_) bm[[c]]$team)
    expect_equal(c(mf[f, paste("lo", t)], mf[f, paste("hi", t)]), ci, tolerance = 1e-8, info = paste(t, f)) }
})

test_that("dimensions: means, d and paired d recomputed; MAT's dimension scores are sums of its z-scores", {
  skip_if(skip_all)
  dm <- rd("dimensions.csv"); bd <- split(D, D$corpus)
  for (j in 1:6) { dim <- paste0("Dimension", j)
    for (c in names(N_)[1:7]) expect_equal(dm[j, paste(c, "mean")], mean(bd[[c]][[dim]]), tolerance = TOL)
    for (i in seq_len(nrow(PAIRS_))[-13]) { r <- PAIRS_[i, 1]; c <- PAIRS_[i, 2]; col <- paste("d", c, "vs", r)
      expect_equal(dm[j, col], d_(bd[[r]][[dim]], bd[[c]][[dim]]), tolerance = TOL, info = paste(dim, col))
      expect_true(dm[j, paste(col, "CI low")] < dm[j, col] && dm[j, col] < dm[j, paste(col, "CI high")]) } }
  # Dimension 1 = sum of signed z-scores (MAT's formula, recovered independently with lm)
  z <- Z[Z$corpus %in% names(N_)[1:7], ]; y <- D$Dimension1[match(paste(z$corpus, z$Filename), paste(D$corpus, D$Filename))]
  zm <- as.matrix(z[setdiff(names(z), c("corpus", "team", "Filename", "Underused_variables", "Overused_variables"))]); zm[is.na(zm)] <- 0
  fit <- lm.fit(zm, y); w <- fit$coefficients; w[is.na(w)] <- 0
  expect_lt(max(abs(fit$residuals)), 0.01); expect_true(all(abs(w[abs(w) > 0.5]) - 1 < 1e-6 | abs(abs(w[abs(w) > 0.5]) - 1) < 1e-6))
  dt <- rd("dimensions_two_taggers.csv")
  for (k in seq_len(nrow(dt))) { pr <- strsplit(dt$comparison[k], " vs ")[[1]]
    expect_equal(dt$`d MAT`[k], d_(bd[[pr[2]]][[paste0("Dimension", dt$dimension[k])]], bd[[pr[1]]][[paste0("Dimension", dt$dimension[k])]]), tolerance = TOL)
    expect_true(dt$`combined CI low`[k] < dt$`d combined`[k] && dt$`d combined`[k] < dt$`combined CI high`[k]) }
})

# ==== 4. checks: numbers and verdicts against their written rules ===================================================
test_that("team robustness: leave-one-team-out, jackknife and verdicts recomputed", {
  skip_if(skip_all)
  tr <- rd("team_robustness.csv"); a <- by$Anthropic; teams <- sort(unique(a$team)); expect_length(teams, 7)
  for (k in seq_len(nrow(tr))) { r <- sub("Anthropic vs ", "", tr$comparison[k]); f <- tr$feature[k]; x <- by[[r]][[f]]
    full <- d_(x, a[[f]]); loo <- vapply(teams, function(t) d_(x, a[[f]][a$team != t]), 0)
    se <- sqrt(6 / 7 * sum((loo - mean(loo))^2)); lo <- full - qt(0.975, 6) * se; hi <- full + qt(0.975, 6) * se
    expect_equal(tr$d[k], full, tolerance = TOL); expect_equal(c(tr$`jackknife lo`[k], tr$`jackknife hi`[k]), c(lo, hi), tolerance = TOL)
    expect_equal(tr$`jackknife beyond 0.5`[k], lo > 0.5 | hi < -0.5)
    holds <- all(abs(loo) > 0.5 & sign(loo) == sign(full))
    expect_equal(tr$verdict[k] == "holds", holds, info = paste(r, f)) }
  for (r in c("SPR", "MICUSP", "DeepMind")) expect_setequal(tr$feature[tr$comparison == paste("Anthropic vs", r)], tfeats[key_(A[tfeats, paste("d Anthropic vs", r)])])
})

test_that("peer-lab check: every d recomputed; every verdict obeys its rule; announcements removed correctly", {
  skip_if(skip_all)
  pl <- rd("peer_lab_checks.csv"); ann <- read.csv(res("announcements.csv"), fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE)
  drop <- ann$text[ann$announcement == "yes"]
  ser <- function(cp, tg, v, dr) { t <- if (tg == "MAT") P else M; s <- t[t$corpus == cp, ]; if (dr) s <- s[!s$Filename %in% drop, ]; s[[v]] }
  for (k in seq_len(nrow(pl))) { r <- pl[k, ]; dr <- isTRUE(r$`without announcements`)
    A_ <- ser("Anthropic", r$tagger, r$variable, dr); s <- sign(r$`theme d`)
    expect_equal(r$`theme d`, d_(ser(r$reference, r$tagger, r$variable, FALSE), A_), tolerance = TOL, info = r$feature)
    for (pe in c("DeepMind", "OpenAI")) { P_ <- ser(pe, r$tagger, r$variable, dr)
      expect_equal(r[[paste("vs", pe)]], d_(P_, A_), tolerance = TOL)
      expect_equal(r[[paste(pe, "vs ref")]], d_(ser(r$reference, r$tagger, r$variable, FALSE), P_), tolerance = TOL) }
    kv <- function(pe) key_(r[[paste("vs", pe)]]) && sign(r[[paste("vs", pe)]]) == s
    sh <- function(pe) key_(r[[paste(pe, "vs ref")]]) && sign(r[[paste(pe, "vs ref")]]) == s
    sec <- all(vapply(c("DeepMind", "OpenAI"), function(pe) if (s > 0) r[[paste("vs", pe, "lo")]] > 0.5 else r[[paste("vs", pe, "hi")]] < -0.5, TRUE))
    v <- r$verdict
    if (grepl("^distinct from both peer labs \\(secure\\)", v)) expect_true(sec, info = v)
    if (grepl("^distinct from both peer labs", v)) expect_true(kv("DeepMind") && kv("OpenAI"), info = paste(r$feature, v))
    if (grepl("^shared with both peer labs", v)) expect_true(sh("DeepMind") && sh("OpenAI") && !(kv("DeepMind") && kv("OpenAI")), info = paste(r$feature, v))
    if (grepl("^shared with DeepMind only", v)) expect_true(sh("DeepMind") && !sh("OpenAI"), info = paste(r$feature, v))
    if (grepl("^shared with OpenAI only", v)) expect_true(sh("OpenAI") && !sh("DeepMind"), info = paste(r$feature, v))
    if (v == "neither") expect_true(!sh("DeepMind") && !sh("OpenAI") && !(kv("DeepMind") && kv("OpenAI")))
    expect_equal(r$`distinct (key vs both)`, kv("DeepMind") && kv("OpenAI") && !(sh("DeepMind") && sh("OpenAI")), info = r$feature) }
  expect_equal(sum(!pl$`without announcements`), sum(pl$`without announcements`))
})

test_that("pre-specified checks A and B: d recomputed from MFTE and verdicts by the rule", {
  skip_if(skip_all)
  ps <- rd("prespecified_checks.csv"); bm <- split(M, M$corpus)
  for (k in which(ps$check == "A")) { f <- ps$MFTE[k]
    a <- d_(bm$SPR[[f]], bm$Anthropic[[f]]); b <- d_(bm$`SPR (re-prepared)`[[f]], bm$`Anthropic (re-prepared)`[[f]])
    c <- d_(bm$MICUSP[[f]], bm$Anthropic[[f]]); e <- d_(bm$MICUSP[[f]], bm$`Anthropic (re-prepared)`[[f]])
    expect_equal(unname(unlist(ps[k, c("d vs SPR original", "d vs SPR re-prepared", "d vs MICUSP original", "d vs MICUSP re-prepared")])),
                 c(a, b, c, e), tolerance = TOL)
    changed <- (key_(a) != (key_(b) && sign(b) == sign(a))) || (key_(c) != (key_(e) && sign(e) == sign(c)))
    expect_equal(startsWith(ps$verdict[k], "sensitive"), changed, info = f) }
  for (k in which(ps$check == "B")) { f <- ps$MFTE[k]; s <- sign(ps$`theme d`[k])
    x <- d_(bm$DeepMind[[f]], bm$Anthropic[[f]]); y <- d_(bm$OpenAI[[f]], bm$Anthropic[[f]])
    expect_equal(c(ps$`d vs DeepMind`[k], ps$`d vs OpenAI`[k]), c(x, y), tolerance = TOL)
    n <- (key_(x) && sign(x) == s) + (key_(y) && sign(y) == s)
    expect_true(startsWith(ps$verdict[k], c("not distinct", "distinct from", "distinct from both")[n + 1]), info = f)
    if (n == 1) expect_false(startsWith(ps$verdict[k], "distinct from both")) }
})

test_that("check D: d with the Trafilatura texts recomputed; verdicts by the rule", {
  skip_if(skip_all)
  tc <- rd("trafilatura_check.csv"); bm <- split(M, M$corpus)
  for (k in seq_len(nrow(tc))) { r <- tc[k, ]
    if (r$mark == "m") { f <- sub("^MFTE ", "", r$MAT); new <- d_(bm[[r$reference]][[f]], bm$`Anthropic (Trafilatura)`[[f]]) }
    else { f <- r$MAT; new <- d_(by[[r$reference]][[f]], by$`Anthropic (Trafilatura)`[[f]])
      expect_equal(r$`d current`, A[f, paste("d Anthropic vs", r$reference)], tolerance = TOL)
      expect_equal(r$mark, if (rob_(A[f, paste("d Anthropic vs", r$reference)], A[f, paste("d Anthropic vs", r$reference, "CI low")],
                                    A[f, paste("d Anthropic vs", r$reference, "CI high")], A[f, paste("delta Anthropic vs", r$reference)])) "*" else "~") }
    expect_equal(r$`d Trafilatura`, new, tolerance = TOL, info = r$feature)
    holds <- key_(new) && sign(new) == sign(r$`d current`)
    expect_equal(r$verdict == "holds", holds, info = r$feature) }
})

test_that("theme tables: every MAT and MFTE cell matches the results files", {
  skip_if(skip_all)
  tt <- readLines(res("theme-tables.md")); th <- read.csv(file.path(DATA, "themes.csv"), check.names = FALSE, stringsAsFactors = FALSE, na.strings = "")
  mf <- rd("mfte_all_features.csv"); rownames(mf) <- mf$feature
  cell <- function(d, mk) paste0(sprintf("%+.2f", d), mk)
  sec <- NA; n <- 0
  for (ln in tt) {
    if (startsWith(ln, "## ")) { sec <- sub("^## ", "", ln); next }
    if (!startsWith(ln, "| ") || startsWith(ln, "| feature") || startsWith(ln, "|---")) next
    p <- trimws(strsplit(ln, "|", fixed = TRUE)[[1]])[-1]; row <- th[th$`theme name` == sec & th$label == p[1], ][1, ]
    for (j in 1:2) { comp <- c("SPR", "MICUSP")[j]; col <- paste("d Anthropic vs", comp)
      if (!is.na(row$MAT) && row$MAT %in% A$feature) {
        f <- row$MAT; mk <- ifelse(key_(A[f, col]), ifelse(rob_(A[f, col], A[f, paste(col, "CI low")], A[f, paste(col, "CI high")], A[f, paste("delta Anthropic vs", comp)]), "*", "~"), "")
        expect_equal(p[2 * j], cell(A[f, col], mk), info = paste(sec, p[1], comp)); n <- n + 1 }
      if (!is.na(row$MFTE) && row$MFTE %in% mf$feature) { k <- mf[row$MFTE, paste("key Anthropic vs", comp)]
        expect_equal(p[2 * j + 1], cell(mf[row$MFTE, col], ifelse(is.na(k), "", k)), info = paste(sec, p[1], comp)); n <- n + 1 } } }
  expect_gt(n, 100)
})

test_that("results document: its key sentences carry the current numbers", {
  skip_if(skip_all || !file.exists("misc/writing/results.html"))
  h <- paste(readLines("misc/writing/results.html", warn = FALSE, encoding = "UTF-8"), collapse = " ")
  for (r in c("SPR", "MICUSP")) { col <- paste("d Anthropic vs", r); k <- tfeats[key_(A[tfeats, col])]
    nr <- sum(rob_(A[k, col], A[k, paste(col, "CI low")], A[k, paste(col, "CI high")], A[k, paste("delta Anthropic vs", r)]))
    expect_match(h, paste0(length(k), " are key, ", nr, " robust|", length(k), " features are key, ", nr, " of them robust"), info = r) }
})

# ==== 5. figures and the results document ===========================================================================
test_that("figures plot the right values on the right rows", {
  skip_if(skip_all || !file.exists(res("figures", "fig1_chapter_features.csv")))
  fg <- function(n) read.csv(res("figures", paste0(n, ".csv")), check.names = FALSE, stringsAsFactors = FALSE,
                             na.strings = c("", "NA"), fileEncoding = "UTF-8-BOM")
  ch <- rd("chapter_features.csv"); bd <- split(D, D$corpus)
  f1 <- fg("fig1_chapter_features")
  for (c in c("SPR", "MICUSP", "Papers")) { s <- f1[f1$corpus == c, ]; col <- paste("d Anthropic vs", c)
    expect_equal(s$`MAT feature`, ch$`MAT feature`)                       # rows in the chapter's order
    expect_equal(s$d, A[s$`MAT feature`, col], tolerance = TOL)
    expect_equal(s$lo, A[s$`MAT feature`, paste(col, "CI low")], tolerance = TOL)
    expect_equal(grepl("†", s$feature), abs(ch$`MAT d (SPR vs MICUSP)`) < 0.3) }   # dagger = MAT does not separate the registers
  f2 <- fg("fig2_replication")
  expect_equal(f2$ours, ch$`MAT d (SPR vs MICUSP)`, tolerance = TOL); expect_equal(f2$their, ch$`their d (SPR vs MICUSP)`)
  f3 <- fg("fig3_dimensions")
  for (k in seq_len(nrow(f3))) expect_equal(f3$v[k], mean(bd[[f3$corpus[k]]][[sub(" ", "", f3$dim[k])]]), tolerance = TOL)
  f4 <- fg("fig4_paired")
  for (k in sample(nrow(f4), 10)) { cp <- f4$corpus[k]; dim <- if (startsWith(f4$dim[k], "Dimension 1")) "Dimension1" else "Dimension4"
    expect_equal(f4$v[k], bd[[cp]][[dim]][bd[[cp]]$Filename == f4$pair[k]], tolerance = TOL) }
  f5 <- fg("fig5_peer_lab")
  for (c in c("SPR", "DeepMind")) { s <- f5[f5$corpus == c, ]; expect_equal(s$d, A[s$`MAT feature`, paste("d Anthropic vs", c)], tolerance = TOL) }
  f6 <- fg("fig6_years"); old <- bd$`Anthropic 2024-25`; now <- bd$Anthropic
  for (k in seq_len(nrow(f6))) { dim <- if (startsWith(f6$dim[k], "Dimension 1")) "Dimension1" else "Dimension2"
    expect_equal(f6$o[k], mean(old[[dim]][old$team == f6$team[k]]), tolerance = TOL)
    expect_equal(f6$n[k], mean(now[[dim]][now$team == f6$team[k]]), tolerance = TOL) }
})

test_that("results document: replication and Dimension 1 sentences carry the current numbers", {
  skip_if(skip_all || !file.exists("misc/writing/results.html"))
  h <- gsub("\\s+", " ", paste(readLines("misc/writing/results.html", warn = FALSE, encoding = "UTF-8"), collapse = " "))
  ch <- rd("chapter_features.csv"); r <- ch$`MAT d (SPR vs MICUSP)`; t <- ch$`their d (SPR vs MICUSP)`
  expect_match(h, sprintf("Of the chapter.s %d key features, %d reach", nrow(ch), sum(abs(r) > 0.5 & sign(r) == sign(t))))
  expect_match(h, sprintf("correlate at r = %.2f", cor(r, t)), fixed = TRUE)
  expect_match(h, sprintf("the articles score %.1f", mean(D$Dimension1[D$corpus == "Anthropic"])), fixed = TRUE)
})

# ==== 6. the analyses added on 2026-12-02 (methodological critique) and the coded samples (tests added 2026-12-03) =====
anova_ <- function(x, g) {       # ICC(1) and eta squared from sums of squares computed here (team_variation.R uses aov)
  ok <- !is.na(x); x <- x[ok]; g <- g[ok]; n <- length(x); grp <- split(x, g); k <- length(grp)
  ni <- vapply(grp, length, 0); mi <- vapply(grp, mean, 0)
  ssb <- sum(ni * (mi - mean(x))^2); ssw <- sum(vapply(grp, function(v) sum((v - mean(v))^2), 0))
  msb <- ssb / (k - 1); msw <- ssw / (n - k); k0 <- (n - sum(ni^2) / n) / (k - 1)
  c(icc = max(0, (msb - msw) / (msb + (k0 - 1) * msw)), eta2 = ssb / (ssb + ssw))
}

test_that("team variation: ICC(1), eta squared, each team against the rest, and the one-voice counts recomputed", {
  skip_if(skip_all || !file.exists(res("team_variation.csv")))
  V <- rd("team_variation.csv"); TV <- rd("team_variation_themes.csv"); DV <- rd("team_variation_dimensions.csv")
  an <- P[P$corpus == "Anthropic", ]; teams <- sort(unique(an$team)); ad <- D[D$corpus == "Anthropic", ]
  expect_setequal(V$feature, tfeats)
  for (i in seq_len(nrow(V))) { f <- V$feature[i]
    expect_equal(c(V$icc[i], V$eta2[i]), unname(anova_(an[[f]], an$team)), tolerance = TOL, info = f)
    for (t in teams) expect_equal(V[i, paste("d", t, "vs rest")], d_(an[[f]][an$team != t], an[[f]][an$team == t]),
                                  tolerance = TOL, info = paste(f, t)) }
  # every theme feature (themes 1-7, MAT features) that is key against a reference corpus is listed once
  th <- read.csv(file.path(DATA, "themes.csv"), check.names = FALSE, stringsAsFactors = FALSE, na.strings = "", fileEncoding = "UTF-8-BOM")
  th <- unique(th$MAT[th$theme %in% as.character(1:7) & !is.na(th$MAT) & th$MAT %in% tfeats])
  want <- unlist(lapply(c("SPR", "MICUSP"), function(r) paste(th[key_(A[th, paste("d Anthropic vs", r)])], r)))
  expect_setequal(paste(TV$MAT, TV$reference), want)
  for (i in seq_len(nrow(TV))) { f <- TV$MAT[i]; ref <- TV$reference[i]; d_all <- A[f, paste("d Anthropic vs", ref)]
    expect_equal(TV$`d all`[i], d_all, tolerance = TOL)
    dt <- vapply(teams, function(t) d_(P[[f]][P$corpus == ref], an[[f]][an$team == t]), 0)
    expect_equal(TV$`teams key, same direction`[i], sum(key_(dt) & sign(dt) == sign(d_all)), info = paste(f, ref))
    expect_equal(TV$`teams opposite direction`[i], sum(sign(dt) != sign(d_all)), info = paste(f, ref))
    expect_equal(c(TV$`team d min`[i], TV$`team d max`[i]), range(dt), tolerance = TOL, info = paste(f, ref)) }
  for (i in seq_len(nrow(DV))) { k <- DV$dimension[i]
    expect_equal(c(DV$icc[i], DV$eta2[i]), unname(anova_(ad[[k]], ad$team)), tolerance = TOL, info = k)
    for (t in teams) expect_equal(DV[i, paste(t, "mean")], mean(ad[[k]][ad$team == t]), tolerance = TOL, info = paste(k, t)) }
})

test_that("feature ranking: every tagger feature once, ordered by |d|, with the mark from the exact values", {
  skip_if(skip_all || !file.exists(res("feature_ranking.csv")))
  RK <- rd("feature_ranking.csv"); RK$mark[is.na(RK$mark)] <- ""
  for (ref in c("SPR", "MICUSP")) { r <- RK[RK$reference == ref, ]; col <- paste("d Anthropic vs", ref)
    expect_setequal(r$feature, tfeats); expect_equal(r$rank, seq_len(nrow(r)))
    expect_equal(r$d, A[r$feature, col], tolerance = TOL); expect_false(is.unsorted(-abs(r$d)))
    rb <- rob_(r$d, A[r$feature, paste(col, "CI low")], A[r$feature, paste(col, "CI high")], A[r$feature, paste("delta Anthropic vs", ref)])
    expect_equal(r$mark, ifelse(!key_(r$d), "", ifelse(rb, "*", "~")), info = ref) }
})

test_that("feature correlations: Spearman's rho recomputed as Pearson's r on ranks (within Anthropic and pooled)", {
  skip_if(skip_all || !file.exists(res("feature_correlations.csv")))
  CC <- rd("feature_correlations.csv")
  sp_ <- function(x, y) { ok <- !is.na(x) & !is.na(y); cor(rank(x[ok]), rank(y[ok])) }
  an <- P[P$corpus == "Anthropic", ]; po <- P[P$corpus %in% c("Anthropic", "SPR", "MICUSP"), ]
  for (k in sample(nrow(CC), 80)) { a <- CC$feature1[k]; b <- CC$feature2[k]
    expect_equal(CC$`rho Anthropic`[k], sp_(an[[a]], an[[b]]), tolerance = TOL, info = paste(a, b))
    expect_equal(CC$`rho pooled`[k], sp_(po[[a]], po[[b]]), tolerance = TOL, info = paste(a, b)) }
})

test_that("coded samples: counts, shares and the unclustered intervals in coding_intervals_R.txt recomputed", {
  f <- res("coding_intervals_R.txt")
  skip_if(!file.exists(f) || !file.exists(file.path(CODING, "imperatives/imperatives_sample.csv")))   # coded files are not shared
  L <- readLines(f, encoding = "UTF-8")
  row_ <- function(section, label) {       # k, n, rounded %, interval low and high from the first matching line
    s <- grep(section, L, fixed = TRUE)[1]; i <- s + grep(label, L[(s + 1):length(L)], fixed = TRUE)[1]
    m <- regmatches(L[i], regexec("(\\d+)/(\\d+)\\s+(\\d+)% \\[\\s*(\\d+)-\\s*(\\d+)%\\]", L[i]))[[1]]
    as.numeric(m[2:6]) }
  I <- read.csv(file.path(CODING, "imperatives/imperatives_sample.csv"), check.names = FALSE, stringsAsFactors = FALSE, fileEncoding = "UTF-8-BOM")
  r <- row_("2. IMPERATIVES", "addressed to the reader")
  expect_equal(r[1:3], c(sum(I$`Claude code` %in% c("T", "P", "C")), nrow(I), round(100 * r[1] / r[2])))
  # the communication-verb and will/we samples quote the press releases, so they are withheld from the public copy
  skip_if(!all(file.exists(c(file.path(CODING, "communication-verbs/coded-sample.csv"), file.path(CODING, "will-we/will_we_sample.csv")))),
          "the coded communication-verb and will/we samples are withheld (WITHHELD.md)")
  V <- read.csv(file.path(CODING, "communication-verbs/coded-sample.csv"), stringsAsFactors = FALSE, fileEncoding = "UTF-8-BOM")
  for (corp in c("Anthropic", "SPR")) { g <- V[V$corpus == corp, ]
    r <- row_("3. COMMUNICATION VERBS", paste0(corp, ": A reporting"))
    expect_equal(r[1:2], c(sum(g$code == "A"), nrow(g)), info = corp)
    ci <- round(100 * binom.test(r[1], r[2])$conf.int)          # no clustering: the exact (Clopper-Pearson) interval
    expect_true(all(abs(r[4:5] - ci) <= 1), info = corp) }
  S <- read.csv(file.path(CODING, "will-we/will_we_sample.csv"), stringsAsFactors = FALSE, fileEncoding = "UTF-8-BOM")
  cl <- grep("^[0-9]+\\s", readLines(file.path(CODING, "will-we/codes_final.txt"), encoding = "UTF-8"), value = TRUE)
  S$code <- sub("^[0-9]+\\s+(\\S+).*$", "\\1", cl)[match(S$id, as.integer(sub("\\s.*$", "", cl)))]
  expect_false(anyNA(S$code))
  for (corp in c("Anthropic", "SPR")) {
    w <- S[S$feature == "will" & S$corpus == corp, ]; r <- row_(paste("WILL -", corp), "writer's stance")
    expect_equal(r[1:2], c(sum(w$code == "S"), nrow(w)), info = corp)
    w <- S[S$feature == "we" & S$corpus == corp, ]; r <- row_(paste("WE -", corp), "own voice (F)")
    expect_equal(r[1:2], c(sum(w$code == "F"), nrow(w)), info = corp) }
})

test_that("draft themes.md: every hand-copied theme-table cell matches the generated theme tables.md", {
  f1 <- res("themes.md"); f2 <- res("theme-tables.md"); skip_if(!file.exists(f1) || !file.exists(f2))
  rows_ <- function(f) { sec <- ""; out <- list()
    for (l in readLines(f, encoding = "UTF-8")) {
      if (grepl("^## ", l)) { sec <- sub("\\.$", "", strsplit(sub("^## ", "", l), " ")[[1]][1]); if (sec %in% c("Framing", "7")) sec <- "F" }
      if (grepl("^\\| ", l) && !grepl("^\\| (feature|---)", l)) { cells <- trimws(strsplit(gsub("^\\||\\|$", "", l), "|", fixed = TRUE)[[1]])
        out[[paste(sec, tolower(gsub("*", "", cells[1], fixed = TRUE)), sep = "|")]] <- cells } }
    out }
  dr <- rows_(f1); ge <- rows_(f2); n <- 0
  # draft: feature, 4 cells vs SPR/students, DeepMind, OpenAI, 2024-25, own paper; generated has a checks column after the 4
  for (k in intersect(names(dr), names(ge))) if (length(dr[[k]]) >= 9) { expect_equal(dr[[k]][2:9], ge[[k]][c(2:5, 7:10)], info = k); n <- n + 1 }
  expect_gt(n, 40)
})

test_that("theme excerpts: every quoted Anthropic article exists, with its team", {
  f <- res("theme-excerpts.md"); skip_if(skip_all || !file.exists(f))
  h <- grep("^\\*\\*Anthropic, ", readLines(f, encoding = "UTF-8"), value = TRUE); expect_gt(length(h), 0)
  an <- P[P$corpus == "Anthropic", ]
  for (x in regmatches(h, regexec("^\\*\\*Anthropic, (.+)\\*\\* \\(([a-z ]+); theme score", h))) {
    expect_true(x[2] %in% an$Filename, info = x[2]); expect_equal(an$team[match(x[2], an$Filename)], x[3], info = x[2]) }
})
