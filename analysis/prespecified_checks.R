# The two pre-specified checks (key feature results/prespecified checks.md), with MFTE 1.6.0.2 (2026-12-02; replaces
# prespecified_checks.py with the same rules).
# A. Text preparation: every theme feature MFTE counts, Anthropic against the press releases and against the student
#    reports, original texts vs texts without titles, headings, captions and short unpunctuated lines
#    (comparison/build_body_only.py). Student reports unchanged. A feature whose key status (|d| > 0.5, same
#    direction) changes is "sensitive to text preparation"; a theme holds if all its key features keep their status.
#    Also the chapter replication (press releases vs student reports) for both versions of the press releases.
# B. Peer labs: every theme feature, Anthropic against DeepMind (48 posts) and OpenAI (62 posts). Direction = the
#    theme's (Anthropic's d against the corpus the feature is key against; press releases first). "Distinct from both
#    peer labs" (pre-specified label: "Anthropic's own") = key against both peers in that direction; "not distinct from
#    the peers" (pre-specified: "AI-lab trait") = key against neither; "distinct from one peer only" (pre-specified:
#    "mixed") = one. Labels revised 2026-12-01; rule unchanged.
# d = the chapter's Cohen's d. Lexical diversity: MATTR400 computed from the texts (check A was pre-specified and run
# with it; MAT was not run on the re-prepared texts); "the" is counted in MFTE's tagged text.
# Input: per_text_mfte.csv (load_data.R), data/themes.csv. Output: prespecified_checks.txt and .csv.
# Run: Rscript analysis/prespecified_checks.R

source("analysis/common.R")
mt <- read_pt("per_text_mfte.csv")
C <- split(mt, mt$corpus)
th <- read_data("themes.csv")
th <- th[th$theme %in% as.character(1:7), ]
f_of <- ifelse(!is.na(th$MFTE), th$MFTE, ifelse(th$MAT %in% c("MATTR400", "TTR"), "MATTR400", ifelse(th$MAT %in% "all_def_art", "the", NA)))
FEATS <- data.frame(theme = th$theme, label = ifelse(f_of %in% "MATTR400", "lexical diversity (MATTR400)", th$label), f = f_of)
FEATS <- FEATS[!is.na(FEATS$f) & FEATS$f %in% names(mt), ]
A0 <- C$Anthropic; S0 <- C$SPR; M <- C$MICUSP; A1 <- C$`Anthropic (re-prepared)`; S1 <- C$`SPR (re-prepared)`
L <- c("The two pre-specified checks (prespecified checks.md), with MFTE 1.6.0.2. d = the chapter's Cohen's d.", "",
       "A. TEXT PREPARATION (original -> re-prepared; MICUSP unchanged)", sprintf("  %-5s %-32s %18s %18s   verdict", "theme", "feature", "vs SPR", "vs MICUSP"))
rows <- list(); by_theme <- list()
for (i in seq_len(nrow(FEATS))) {
  t <- FEATS$theme[i]; lab <- FEATS$label[i]; f <- FEATS$f[i]
  a <- dfun(S0[[f]], A0[[f]]); b <- dfun(S1[[f]], A1[[f]]); c <- dfun(M[[f]], A0[[f]]); e <- dfun(M[[f]], A1[[f]])
  changed <- c("SPR", "MICUSP")[c((abs(a) > KEY) != key_in(b, sign(a)), (abs(c) > KEY) != key_in(e, sign(c)))]
  was <- abs(a) > KEY || abs(c) > KEY
  v <- if (length(changed)) paste0("sensitive to text preparation (", paste(changed, collapse = ", "), ")") else if (was) "holds" else "not key"
  if (was || length(changed)) by_theme[[t]] <- c(by_theme[[t]], !length(changed))
  rows[[length(rows) + 1]] <- data.frame(check = "A", theme = t, feature = lab, MFTE = f, `d vs SPR original` = a, `d vs SPR re-prepared` = b,
                                         `d vs MICUSP original` = c, `d vs MICUSP re-prepared` = e, verdict = v, check.names = FALSE)
  L <- c(L, sprintf("  %-5s %-32s %s -> %s     %s -> %s    %s", t, lab, f2(a), f2(b), f2(c), f2(e), v))
}
L <- c(L, paste0("  Themes: ", paste(sprintf("%s %s (%d/%d)", names(by_theme), ifelse(vapply(by_theme, all, TRUE), "holds", "partly sensitive"),
                                             vapply(by_theme, sum, 0), lengths(by_theme)), collapse = "; ")))
# the chapter's features MFTE measures, as pre-specified for check A (MATTR400 for TTR, "the" counted in MFTE's text)
CH <- data.frame(chapter = c("vb_comm", "nn_proper", "nn_common", "nn_all", "word_length", "vb_past", "tt_ratio", "jj_time",
                             "sub_conj_cond", "jj_pred", "vb_be", "all_def_art", "vb_present", "passive_all", "nn_place", "mod_all",
                             "passive_short", "mod_necess", "mod_pred"),
                 f = c("COMM", "NNP", "NNcommon", "NN", "AWL", "VBD", "MATTR400", "JJTIME", "COND", "JJPR", "BEMA", "the", "VPRT", "PASSall",
                       "NNPLACE", "MD_all", "PASS", "MDNE", "MDPREDall"))
chap <- read_data("chapter_key_features.csv")
CH$theirs <- chap$`their d (SPR vs MICUSP)`[match(CH$chapter, chap$`their feature`)]
stopifnot(!anyNA(CH$theirs))
for (nm in c("original", "re-prepared")) {
  S <- if (nm == "original") S0 else S1; x <- vapply(CH$f, function(f) dfun(M[[f]], S[[f]]), 0)
  L <- c(L, sprintf("  Chapter replication, press releases %s: r %.2f; key with the chapter's sign %d of %d; mean |d - chapter| %.2f", nm,
                    cor(CH$theirs, x), sum(abs(x) > KEY & sign(x) == sign(CH$theirs)), nrow(CH), mean(abs(x - CH$theirs))))
}
DM <- C$DeepMind; OA <- C$OpenAI
L <- c(L, "", "B. PEER LABS (direction = the theme's: Anthropic vs SPR if key there, else vs MICUSP)",
       sprintf("  %-5s %-32s %8s %12s %10s   verdict", "theme", "feature", "theme d", "vs DeepMind", "vs OpenAI"))
byt <- list()
for (i in seq_len(nrow(FEATS))) {
  t <- FEATS$theme[i]; lab <- FEATS$label[i]; f <- FEATS$f[i]
  a <- dfun(S0[[f]], A0[[f]]); c <- dfun(M[[f]], A0[[f]])
  base <- if (abs(a) > KEY) a else if (abs(c) > KEY) c else next
  s <- sign(base); x <- dfun(DM[[f]], A0[[f]]); y <- dfun(OA[[f]], A0[[f]]); n <- key_in(x, s) + key_in(y, s)
  # "not distinct" means only that Anthropic is not key against the peers; whether the peers share the trait is tested
  # directly in peer_lab_checks.R
  v <- c("not distinct from the peers", paste("distinct from", if (key_in(x, s)) "DeepMind" else "OpenAI", "only"), "distinct from both peer labs")[n + 1]
  fu <- c("DeepMind", "OpenAI")[c(key_in(x, -s), key_in(y, -s))]
  if (length(fu)) v <- paste0(v, "; peers go further (", paste(fu, collapse = ", "), ")")
  byt[[t]] <- rbind(byt[[t]], data.frame(lab = lab, own = n == 2))
  rows[[length(rows) + 1]] <- data.frame(check = "B", theme = t, feature = lab, MFTE = f, `theme d` = base, `d vs DeepMind` = x,
                                         `d vs OpenAI` = y, verdict = v, check.names = FALSE)
  L <- c(L, sprintf("  %-5s %-32s %8s %12s %10s   %s", t, lab, f2(base), f2(x), f2(y), v))
}
# theme verdicts per feature as pre-specified, and with each construct counted once (theme 3's three verb measures are
# one construct; lexical density, computed from the other word classes, is left out; passives are one construct)
CON <- c("finite verbs" = "verbs", "lexical verbs (Biber 2006 classes)" = "verbs", "activity verbs" = "verbs",
         "all passives" = "passives", "agentless passives" = "passives", "lexical density" = NA)
L <- c(L, "  Themes distinct from both peer labs (\"Anthropic's own\" in the pre-specified rule if most are):")
for (t in names(byt)) {
  v <- byt[[t]]; con <- ifelse(v$lab %in% names(CON), CON[v$lab], v$lab); k <- !is.na(con)
  cs <- tapply(v$own[k], con[k], any); maj <- function(a, n) if (a > n / 2) " (most)" else ""
  L <- c(L, sprintf("    %s: per feature %d/%d%s, per construct %d/%d%s", t, sum(v$own), nrow(v), maj(sum(v$own), nrow(v)),
                    sum(cs), length(cs), maj(sum(cs), length(cs))))
}
L <- c(L, "  MFTE features only; theme features only MAT counts are tested in peer_lab_checks.R.",
       sprintf("  OpenAI: %d posts, mean %.0f words (MFTE); DeepMind: %d posts.", nrow(OA), mean(OA$Words), nrow(DM)))
R <- do.call(rbind, lapply(rows, function(r) { for (k in setdiff(c("d vs SPR original", "d vs SPR re-prepared", "d vs MICUSP original",
  "d vs MICUSP re-prepared", "theme d", "d vs DeepMind", "d vs OpenAI"), names(r))) r[[k]] <- NA; r }))
write_exact(R, file.path(RES, "prespecified_checks.csv"))
writeLines(L, file.path(RES, "prespecified_checks.txt")); cat(tail(L, 12), sep = "\n")
