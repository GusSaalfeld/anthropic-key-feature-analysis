# Check D (key feature results/prespecified checks.md D, rule written before extraction): do the results depend on
# this study's own extraction? The three AI-lab corpora re-extracted with Trafilatura (comparison/extract_trafilatura.py)
# and tagged with MAT (same settings) and MFTE, compared with the main results (2026-12-02; replaces trafilatura_check.py
# with the same rule).
# MFTE-only theme features (lexical density, imperatives, the verb measures ...) are tested with MFTE on both
# extractions; the test for them is: still key, same direction.
# Reading rule (fixed before extraction):
#   - independent of extraction if every robust (*) theme feature against the press releases or the student reports
#     stays key in the same direction, and the three "distinct from both peer labs (secure)" features stay key
#     against both labs in the same direction;
#   - borderline (~) features that cross the cut-off are listed as sensitive to extraction;
#   - a robust theme feature that falls below 0.5 or changes direction is dependent on extraction.
# Input: per_text_features.csv, per_text_mfte.csv, per_text_dimensions.csv (load_data.R), all_features.csv
# (key_features.R), data/themes.csv. Output: trafilatura_check.txt and .csv.  Run: Rscript analysis/trafilatura_check.R

source("analysis/common.R")
pt <- read_pt("per_text_features.csv"); mt <- read_pt("per_text_mfte.csv"); dm <- read_pt("per_text_dimensions.csv")
af <- read_res("all_features.csv"); rownames(af) <- af$feature
cur <- split(pt, pt$corpus); MF <- split(mt, mt$corpus); DM <- split(dm, dm$corpus)
T_ <- function(lab) paste(lab, "(Trafilatura)")
features <- setdiff(names(pt), c("corpus", "team", "Filename", "MATTR400", "MATTR100", "MTLD"))
th <- read_data("themes.csv")
th <- th[th$theme %in% as.character(1:7), ]
cur_mark <- function(ref, f) { c <- paste("d Anthropic vs", ref)
  mark(af[f, c], af[f, paste(c, "CI low")], af[f, paste(c, "CI high")], af[f, paste("delta Anthropic vs", ref)]) }

rows <- list(); untested <- character()
for (i in seq_len(nrow(th))) {
  t <- th$theme[i]; lab <- th$label[i]; mat <- th$MAT[i]; mf <- th$MFTE[i]
  if (is.na(mat) || !mat %in% features || all(is.na(cur[[T_("Anthropic")]][[mat]]))) {
    if (!is.na(mf) && mf %in% names(mt)) {
      for (ref in c("SPR", "MICUSP")) {
        old <- dfun(MF[[ref]][[mf]], MF$Anthropic[[mf]]); if (abs(old) <= KEY) next
        new <- dfun(MF[[ref]][[mf]], MF[[T_("Anthropic")]][[mf]])
        rows[[length(rows) + 1]] <- data.frame(theme = t, feature = lab, MAT = paste("MFTE", mf), reference = ref, mark = "m", `d current` = old,
          `d Trafilatura` = new, verdict = if (abs(new) > KEY && sign(new) == sign(old)) "holds" else "DEPENDS ON EXTRACTION", check.names = FALSE)
      }
    } else untested <- c(untested, paste(t, lab))
    next
  }
  for (ref in c("SPR", "MICUSP")) {
    m <- cur_mark(ref, mat); if (m == "") next
    new <- dfun(cur[[ref]][[mat]], cur[[T_("Anthropic")]][[mat]]); old <- af[mat, paste("d Anthropic vs", ref)]
    same <- abs(new) > KEY && sign(new) == sign(old)
    rows[[length(rows) + 1]] <- data.frame(theme = t, feature = lab, MAT = mat, reference = ref, mark = m, `d current` = old, `d Trafilatura` = new,
      verdict = if (same) "holds" else if (m == "*") "DEPENDS ON EXTRACTION" else "sensitive to extraction (borderline)", check.names = FALSE)
  }
}
R <- do.call(rbind, rows); R <- R[!duplicated(R[c("feature", "reference")]), ]

PEER <- data.frame(label = c("attributive adjectives", "word length", "lexical density", "pronoun it", "pro-verb do", "indefinite pronouns",
                             "demonstrative pronouns", "phrasal coordination", "all nouns", "adverbs"),
                   f = c("JJ", "AWL", "MFTE:LDE", "PIT", "[PROD]", "INPR", "DEMP", "PHC", "nn_all_st", "RB"),
                   tier = c("secure", "secure", "secure", rep("", 7)))
P <- do.call(rbind, lapply(seq_len(nrow(PEER)), function(i) {
  f <- PEER$f[i]; src <- if (startsWith(f, "MFTE:")) MF else cur; g <- sub("^MFTE:", "", f)
  o <- data.frame(feature = PEER$label[i], tier = PEER$tier[i], check.names = FALSE)
  for (p in c("DeepMind", "OpenAI")) {
    o[[paste("vs", p, "current")]] <- dfun(src[[p]][[g]], src$Anthropic[[g]])
    o[[paste("vs", p, "Trafilatura")]] <- dfun(src[[T_(p)]][[g]], src[[T_("Anthropic")]][[g]])
  }
  s <- sign(o$`vs DeepMind current`)
  o$`still key against both` <- all(vapply(c("DeepMind", "OpenAI"), function(p) { x <- o[[paste("vs", p, "Trafilatura")]]; abs(x) > KEY && sign(x) == s }, TRUE))
  o
}))
dim_lines <- vapply(c("SPR", "MICUSP", "DeepMind", "OpenAI"), function(ref) {
  rt <- if (!is.null(DM[[T_(ref)]])) DM[[T_(ref)]] else DM[[ref]]          # the reference's own Trafilatura texts if any
  sprintf("   %-8s %s -> %s", ref, f2(dfun(DM[[ref]]$Dimension1, DM$Anthropic$Dimension1)),
          f2(dfun(rt$Dimension1, DM[[T_("Anthropic")]]$Dimension1)))
}, "")
L <- c("Check D: the three AI-lab corpora extracted with Trafilatura, tagged with MAT and MFTE, against the main results.", "")
for (lab in c("Anthropic", "DeepMind", "OpenAI"))
  L <- c(L, sprintf("%s: %d texts; mean words per text current %.0f, Trafilatura %.0f", lab, nrow(DM[[T_(lab)]]), mean(DM[[lab]]$Tokens), mean(DM[[T_(lab)]]$Tokens)))
rob <- R[R$mark == "*", ]; mft <- R[R$mark == "m", ]
L <- c(L, "", sprintf("1. THEME FEATURES, Anthropic (Trafilatura) vs press releases / student reports (unchanged): %d key feature-comparisons tested, %d of them robust (*)", nrow(R), nrow(rob)),
       sprintf("   robust (*) that stay key in the same direction: %d of %d", sum(rob$verdict == "holds"), nrow(rob)),
       sprintf("   borderline (~) that cross the cut-off: %d of %d", sum(R$verdict == "sensitive to extraction (borderline)"), sum(R$mark == "~")),
       sprintf("   MFTE-only (m) that stay key in the same direction: %d of %d", sum(mft$verdict == "holds"), nrow(mft)),
       sprintf("   %-2s %-30s vs %-6s %-1s  d %s -> %s  %s", R$theme, substr(R$feature, 1, 30), R$reference, R$mark, f2(R$`d current`), f2(R$`d Trafilatura`), R$verdict),
       "   (mark m = MFTE-only feature, tested with MFTE on both extractions; key in the same direction = holds)")
if (length(untested)) L <- c(L, paste("   not tested:", paste(untested, collapse = ", ")))
L <- c(L, "", "2. DISTINCT FROM BOTH PEER LABS (both labs re-extracted with Trafilatura)",
       sprintf("   %-24s %-8s DeepMind %s -> %s; OpenAI %s -> %s   %s", P$feature, P$tier, f2(P$`vs DeepMind current`), f2(P$`vs DeepMind Trafilatura`),
               f2(P$`vs OpenAI current`), f2(P$`vs OpenAI Trafilatura`), ifelse(P$`still key against both`, "still key against both", "NOT key against both")),
       "", "3. DIMENSION 1 (MAT), Anthropic vs ...: current -> Trafilatura",
       unname(dim_lines))
ok <- all(rob$verdict == "holds") && all(P$`still key against both`[P$tier == "secure"]) && all(mft$verdict == "holds")
L <- c(L, "", paste0("READING (rule D): ", if (ok) "the tested results do NOT depend on this study's extraction." else "some results depend on the extraction (see above).",
                     if (length(untested)) paste0(" Not tested: ", paste(untested, collapse = ", "), ".") else " Every theme feature was tested."))
writeLines(L, file.path(RES, "trafilatura_check.txt")); write_exact(R, file.path(RES, "trafilatura_check.csv")); cat(tail(L, 3), sep = "\n")
