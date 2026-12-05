# Biber's (1988) dimensions with both taggers: are the dimension results the same when MFTE's counts replace MAT's?
# (2026-12-02; replaces dimensions_two_taggers.py)
#
# MAT scores a dimension as a sum of z-scores: z = (rate - Biber's 1988 mean) / Biber's SD for each feature, added (+)
# or subtracted (-) as the feature loads on the dimension (MAT 1.3.3 keeps only features with a Biber mean above 1).
# Both parts are recovered exactly from MAT's own output, so nothing is assumed:
#   - the formula: each MAT Dimension score regressed on the text's z-scores gives weights of exactly +1, -1 or 0
#   - Biber's mean and SD for each feature: MAT's z-score regressed on MAT's rate (an exact linear fit)
# MFTE's rates (per 100 words, the unit of MAT's rates) are then standardised with the same means and SDs.
# Three versions of each dimension, for every text:
#   MAT                the published score
#   shared: MAT, MFTE  only the features both taggers count, from each tagger - the difference is the tagger alone
#   combined           MFTE's count wherever MFTE has the feature, MAT's for the rest
# A pairing is used only if the two taggers' per-text rates correlate at r >= 0.70 over all texts (listed below).
# 95% interval of the combined score's d: as in key_features.R (CR2; Anthropic's teams as clusters, every other text its own).
# Input: per_text_features.csv, per_text_zscores.csv, per_text_dimensions.csv, per_text_mfte.csv (load_data.R).
# Output: dimensions_two_taggers.txt and .csv, dimensions_anthropic_articles.csv.  Run: Rscript analysis/dimensions_two_taggers.R

source("analysis/common.R")
CORP <- CORPORA
S <- read_pt("per_text_features.csv"); Z <- read_pt("per_text_zscores.csv"); D <- read_pt("per_text_dimensions.csv")
MF <- read_pt("per_text_mfte.csv")
key <- function(x) paste(x$corpus, x$Filename)
Z <- Z[Z$corpus %in% CORP, ]
iS <- match(key(Z), key(S)); iD <- match(key(Z), key(D)); iM <- match(key(Z), key(MF))
if (anyNA(iS) || anyNA(iD) || anyNA(iM)) stop("texts missing from per_text_features, per_text_dimensions or per_text_mfte: ",
                                              paste(head(key(Z)[is.na(iS) | is.na(iD) | is.na(iM)], 5), collapse = "; "))
S <- S[iS, ]; D <- D[iD, ]; M <- MF[iM, ]
per100 <- setdiff(names(M)[vapply(M, is.numeric, TRUE)], c("Words", "AWL", "TTR", "LDE", "MATTR400", "ACTshare"))
M[per100] <- M[per100] / 10                                   # back to MFTE's per 100 words, MAT's unit
M$NOMZ_all <- M$NOMZ_any                                      # Biber's suffix rule on MFTE's nouns (any NN tag)
R_MIN <- 0.70
PAIR <- list(AMP = "AMP", AWL = "AWL", CAUS = "CUZ", CONC = "CONC", COND = "COND", DEMO = "DEMO", DPAR = "DMA", DWNT = "DWNT",
             EMPH = "EMPH", EX = "EX", FPP1 = "PP1all", HDG = "HDG", INPR = "QUPR", JJ = "JJAT", NEMD = "MDNE", NN = "NN",
             NOMZ = "NOMZ_all", PIN = "IN", PIT = "PIT", PLACE = "PLACE", POMD = c("MDCA", "MDCO", "MDMM"), PRED = "JJPR",
             PRMD = c("MDWO", "MDWS"), RB = "RB", SPP2 = "PP2", TIME = "TIME", TPP3 = "PP3all", VBD = "VBD", VPRT = "VPRT",
             XX0 = "XX0", "[BEMA]" = "BEMA", "[CONT]" = "CONT", "[PASS]" = "PASS", "[PEAS]" = "PEAS", "[SPAU]" = "SPLIT",
             "[STPR]" = "STPR", "[THATD]" = "THATD", "[WHCL]" = "WHSC", "[WHQU]" = "WHQU")
mf <- function(f, rows = TRUE) rowSums(M[rows, PAIR[[f]], drop = FALSE])
feats <- setdiff(names(Z), c("corpus", "team", "Filename", "Underused_variables", "Overused_variables"))
Zm <- as.matrix(Z[feats]); Zm[is.na(Zm)] <- 0
L <- c("Biber's (1988) dimensions with both taggers (MAT and MFTE). See the script's header for the method.")

# 1. the formula: least squares of each dimension on the z-scores (a feature MAT never scores is aliased: weight 0)
weights <- list()
for (k in 1:6) {
  y <- D[[paste0("Dimension", k)]]
  coef <- qr.coef(qr(Zm), y); coef[is.na(coef)] <- 0
  if (max(abs(Zm %*% coef - y)) >= 0.01) stop("Dimension ", k, ": MAT formula not recovered")
  w <- round(coef); names(w) <- feats; weights[[k]] <- w[abs(coef) > 0.5]
}
# 2. Biber's norms and 3. the pairings
norm <- list(); valid <- list()
L <- c(L, "", sprintf("1. FEATURE PAIRINGS (per-text r between MAT's and MFTE's rates, %d texts; used if r >= %.2f)", nrow(Z), R_MIN))
for (f in sort(unique(unlist(lapply(weights, names))), method = "radix")) {
  x <- S[[f]]; z <- Zm[, f]; ok <- !is.na(x)
  ab <- coef(lm(z[ok] ~ x[ok])); norm[[f]] <- c(mean = -ab[[1]] / ab[[2]], sd = 1 / ab[[2]])
  dims <- paste(which(vapply(weights, function(w) f %in% names(w), TRUE)), collapse = ", ")
  if (f %in% names(PAIR)) {
    m <- mf(f); r <- cor(x[ok], m[ok]); valid[[f]] <- r >= R_MIN
    L <- c(L, sprintf("  D%-4s %-9s <-> %-16s r = %.2f  means %6.2f vs %6.2f%s", dims, f, paste(PAIR[[f]], collapse = "+"), r,
                      mean(x, na.rm = TRUE), mean(m[ok]), if (r >= R_MIN) "" else "   NOT USED"))
  } else L <- c(L, sprintf("  D%-4s %-9s     (no MFTE equivalent: MAT only)", dims, f))
}
# the features each dimension can take from MFTE (paired with r >= R_MIN)
SHARED <- lapply(weights, function(w) names(w)[vapply(names(w), function(f) isTRUE(valid[[f]]), TRUE)])
scores <- function(rows, k) {
  w <- weights[[k]]; shared <- SHARED[[k]]
  mat <- D[[paste0("Dimension", k)]][rows]
  s_mat <- if (length(shared)) rowSums(sweep(Zm[rows, shared, drop = FALSE], 2, w[shared], `*`)) else 0 * mat
  s_mfte <- if (length(shared)) rowSums(vapply(shared, function(f) w[[f]] * (mf(f, rows) - norm[[f]][["mean"]]) / norm[[f]][["sd"]], numeric(sum(rows)))) else 0 * mat
  data.frame(MAT = mat, `shared MAT` = s_mat, `shared MFTE` = s_mfte, combined = mat - s_mat + s_mfte, check.names = FALSE)
}
PAIRS2 <- list(c("MICUSP", "SPR"), c("SPR", "Anthropic"), c("MICUSP", "Anthropic"), c("DeepMind", "Anthropic"), c("Papers", "Anthropic"),
               c("Anthropic 2024-25", "Anthropic"), c("OpenAI", "Anthropic"), c("SPR", "OpenAI"))
rows <- list()
for (k in 1:6) {
  w <- weights[[k]]; shared <- SHARED[[k]]
  L <- c(L, "", sprintf("2.%d DIMENSION %d: %s", k, k, DIM_LABELS[k]),
         sprintf("   features: %s   (* = MAT only; MFTE has %d of %d)", paste0(ifelse(w > 0, "+", "-"), names(w), ifelse(names(w) %in% shared, "", "*"), collapse = ", "),
                 length(shared), length(w)))
  sc <- lapply(setNames(CORP, CORP), function(c) scores(Z$corpus == c, k))
  L <- c(L, paste0("   means (MAT | combined): ", paste(sprintf("%s %+.1f | %+.1f", CORP, vapply(sc, function(s) mean(s$MAT), 0),
                                                              vapply(sc, function(s) mean(s$combined), 0)), collapse = ", ")),
         sprintf("   %-32s %6s %11s %12s %26s", "comparison", "MAT", "shared:MAT", "shared:MFTE", "combined [95% CI]"))
  for (p in PAIRS2) {
    v <- vapply(c("MAT", "shared MAT", "shared MFTE", "combined"), function(c) dfun(sc[[p[1]]][[c]], sc[[p[2]]][[c]]), 0)
    ci <- ci_d(sc[[p[1]]]$combined, sc[[p[2]]]$combined, if (p[1] %in% TEAMED) Z$team[Z$corpus == p[1]], if (p[2] %in% TEAMED) Z$team[Z$corpus == p[2]])
    lo <- ci$lo; hi <- ci$hi
    L <- c(L, sprintf("   %-32s %s %11s %12s %12s [%s, %s]%s", paste(p[2], "vs", p[1]), f2(v[1]), f2(v[2]), f2(v[3]), f2(v[4]), f2(lo), f2(hi),
                      if (length(shared) >= length(w) / 2) "" else "   (MFTE has under half the features)"))
    rows[[length(rows) + 1]] <- data.frame(dimension = k, comparison = paste(p[2], "vs", p[1]), features = length(w), `MFTE has` = length(shared),
                                           `d MAT` = v[1], `d shared MAT` = v[2], `d shared MFTE` = v[3], `d combined` = v[4],
                                           `combined CI low` = lo, `combined CI high` = hi, check.names = FALSE)
  }
}
L <- c(L, "", "3. WHAT DRIVES EACH DIFFERENCE: contribution of each feature = its sign x (Anthropic mean z - comparison mean z);",
       "   the contributions add up to the difference in mean dimension score. MAT | MFTE (MFTE only where it has the feature)")
for (k in 1:6) for (ref in c("SPR", "MICUSP", "DeepMind", "OpenAI")) {
  w <- weights[[k]]; ra <- Z$corpus == "Anthropic"; rr <- Z$corpus == ref
  con <- t(vapply(names(w), function(f) c(w[[f]] * (mean(Zm[ra, f]) - mean(Zm[rr, f])),
            if (isTRUE(valid[[f]])) w[[f]] * (mean(mf(f, ra)) - mean(mf(f, rr))) / norm[[f]][["sd"]] else NA), c(0, 0)))
  con <- con[order(-abs(con[, 1])), , drop = FALSE]; big <- abs(con[, 1]) >= 0.3
  L <- c(L, sprintf("   D%d Anthropic vs %s (mean difference %+.1f): %s", k, ref, sum(con[, 1]),
                    paste0(rownames(con)[big], " ", sprintf("%+.1f", con[big, 1]), ifelse(is.na(con[big, 2]), "", sprintf(" | %+.1f", con[big, 2])), collapse = "; ")))
}
L <- c(L, "", "Reading: \"shared: MAT\" and \"shared: MFTE\" use the same features, so their difference is the tagger; \"combined\"",
       "against \"MAT\" is the published score with MFTE substituted wherever it can be. Where MFTE has under half a",
       "dimension's features, the combined score is still mostly MAT's.")
write_exact(do.call(rbind, rows), file.path(RES, "dimensions_two_taggers.csv"))
ra <- Z$corpus == "Anthropic"
per <- data.frame(article = Z$Filename[ra], team = Z$team[ra], check.names = FALSE)
for (k in 1:6) { s <- scores(ra, k); per[[sprintf("D%d MAT", k)]] <- s$MAT; per[[sprintf("D%d combined", k)]] <- s$combined }
write_exact(per, file.path(RES, "dimensions_anthropic_articles.csv"))
writeLines(L, file.path(RES, "dimensions_two_taggers.txt"))
