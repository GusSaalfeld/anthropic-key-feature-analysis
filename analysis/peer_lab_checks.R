# Peer-lab checks (2026-12-02). Same features, rules and labels as before; the intervals follow check E, the method
# (prespecified checks.md E; analysis/common.R ci_d):
#   vs DeepMind, vs OpenAI   Anthropic against each peer lab: d (effectsize, chapter formula) with a cluster-robust
#                            95% interval from clubSandwich (CR2, Satterthwaite; clusters = Anthropic's 7 teams,
#                            every peer post its own cluster), and the team-jackknife interval (flag J)
#   peers vs ref             each peer against the same reference corpus in the theme's direction (the direct test of
#                            sharing): d with the CR2 interval, every text its own cluster (before 2026-12-02 a
#                            percentile bootstrap)
# Verdict, first that applies (as before):
#   distinct from both peer labs (secure)   both intervals wholly beyond 0.5 in the theme's direction
#   distinct from both peer labs            key (|d| > 0.5) against both
#   more than both peers                    both intervals exclude 0, not key against both
#   shared with both peer labs              both peers key against the reference ("(secure)" if both direct-test
#                                           intervals are wholly beyond 0.5, else "(near the cut-off: ...)")
#   shared with DeepMind / OpenAI only      one peer is;  neither  otherwise
#   For distinct / more-than-both features the peers also show: "Anthropic furthest along a shared direction",
#   "more than both peers, along a shared direction", "; <peer> shares the direction". "; peers go further (...)"
#   where Anthropic is key against a peer in the opposite direction. " J(...)" where a team-jackknife interval does
#   not support the tier.
# Theme counts per feature and per construct (verb measures one construct; lexical density left out; passives one).
# Announcement sensitivity: everything again without the announcements of all three AI-lab corpora
# (announcements.csv). MAT where MAT counts the feature, MFTE otherwise.
# Input: per_text_features.csv, per_text_mfte.csv (load_data.R), data/themes.csv, announcements.csv.
# Output: key feature results/peer_lab_checks.txt and .csv.  Run: Rscript analysis/peer_lab_checks.R

source("analysis/common.R")
PEERS <- c("DeepMind", "OpenAI")
MAT <- read_pt("per_text_features.csv")
MF <- read_pt("per_text_mfte.csv")
th <- read_data("themes.csv")
th[is.na(th)] <- ""
ann <- read_res("announcements.csv")
ANN <- ann$text[ann$announcement == "yes"]
team_of <- setNames(MAT$team[MAT$corpus == "Anthropic"], MAT$Filename[MAT$corpus == "Anthropic"])

th <- th[th$theme %in% as.character(1:7), ]
FEATS <- list()
for (k in seq_len(nrow(th))) {
  r <- th[k, ]
  if (r$MAT != "" && r$MAT %in% names(MAT)) FEATS[[length(FEATS) + 1]] <- list(th = r$theme, label = r$label, tagger = "MAT", f = r$MAT, mf = r$MFTE)
  else if (r$MFTE != "" && r$MFTE %in% names(MF)) FEATS[[length(FEATS) + 1]] <- list(th = r$theme, label = r$label, tagger = "MFTE", f = r$MFTE, mf = "")
}
CON <- c("finite verbs" = "verbs", "lexical verbs (Biber 2006 classes)" = "verbs", "activity verbs" = "verbs",
         "all passives" = "passives", "agentless passives" = "passives", "by-passives" = "passives", "lexical density" = NA)

series <- function(corpus, tagger, f, drop = FALSE) {
  t <- if (tagger == "MAT") MAT else MF
  s <- t[t$corpus == corpus, c("Filename", f)]
  if (drop) s <- s[!s$Filename %in% ANN, ]
  s[!is.na(s[[f]]), ]
}
dd <- function(x, y) suppressWarnings(cohens_d(y, x, pooled_sd = FALSE, ci = NULL)$Cohens_d)
beyond <- function(lo, hi, cut, s) if (s > 0) lo > cut else hi < -cut

cluster_ci <- function(P, A) {                     # Anthropic vs peer: CR2, clusters = Anthropic's teams
  ci <- ci_d(P[[2]], A[[2]], NULL, team_of[A$Filename]); c(ci$lo, ci$hi)
}
jack <- function(P, A) {
  tm <- team_of[A$Filename]; teams <- unique(tm); g <- length(teams)
  v <- vapply(teams, function(t) dfun(P[[2]], A[[2]][tm != t]), 0)
  se <- sqrt((g - 1) / g * sum((v - mean(v))^2)); full <- dfun(P[[2]], A[[2]])
  full + c(-1, 1) * qt(0.975, g - 1) * se
}
ref_ci <- function(R, P) {                         # peer vs reference: CR2, every text its own cluster
  ci <- ci_d(R[[2]], P[[2]]); c(ci$lo, ci$hi)
}

verdict <- function(F, drop) {
  A <- series("Anthropic", F$tagger, F$f, drop)
  a <- dfun(series("SPR", F$tagger, F$f)[[2]], A[[2]]); m <- dfun(series("MICUSP", F$tagger, F$f)[[2]], A[[2]])
  ref <- if (abs(a) > KEY) "SPR" else if (abs(m) > KEY) "MICUSP" else return(NULL)
  base <- if (ref == "SPR") a else m; s <- sign(base)
  R <- series(ref, F$tagger, F$f)
  o <- list(theme = F$th, feature = F$label, tagger = F$tagger, variable = F$f, reference = ref, `theme d` = base)
  for (p in PEERS) {
    P <- series(p, F$tagger, F$f, drop)
    o[[paste("vs", p)]] <- dd(P[[2]], A[[2]])
    ci <- cluster_ci(P, A); o[[paste("vs", p, "lo")]] <- ci[1]; o[[paste("vs", p, "hi")]] <- ci[2]
    jk <- jack(P, A); o[[paste("vs", p, "jk lo")]] <- jk[1]; o[[paste("vs", p, "jk hi")]] <- jk[2]
    o[[paste(p, "vs ref")]] <- dd(R[[2]], P[[2]])
    br <- ref_ci(R, P); o[[paste(p, "vs ref lo")]] <- br[[1]]; o[[paste(p, "vs ref hi")]] <- br[[2]]
  }
  g <- function(n) o[[n]]
  sec <- all(vapply(PEERS, function(p) beyond(g(paste("vs", p, "lo")), g(paste("vs", p, "hi")), KEY, s), TRUE))
  kb <- all(vapply(PEERS, function(p) key_in(g(paste("vs", p)), s), TRUE))
  mtb <- all(vapply(PEERS, function(p) beyond(g(paste("vs", p, "lo")), g(paste("vs", p, "hi")), 0, s), TRUE))
  sh <- PEERS[vapply(PEERS, function(p) key_in(g(paste(p, "vs ref")), s), TRUE)]
  if (isTRUE(sec) || kb || isTRUE(mtb)) {
    tier <- if (isTRUE(sec)) "distinct from both peer labs (secure)" else if (kb) "distinct from both peer labs" else "more than both peers"
    v <- if (length(sh) == 2) { if (kb) paste0("Anthropic furthest along a shared direction", if (isTRUE(sec)) " (secure)" else "")
                                else "more than both peers, along a shared direction" }
         else if (length(sh) == 1) paste0(tier, "; ", sh, " shares the direction") else tier
    cut <- if (isTRUE(sec)) KEY else 0
    jf <- PEERS[!vapply(PEERS, function(p) beyond(g(paste("vs", p, "jk lo")), g(paste("vs", p, "jk hi")), cut, s), TRUE)]
    if (length(jf)) v <- paste0(v, " J(", paste(jf, collapse = ", "), ")")
  } else if (length(sh) == 2) {
    near <- PEERS[!vapply(PEERS, function(p) beyond(g(paste(p, "vs ref lo")), g(paste(p, "vs ref hi")), KEY, s), TRUE)]
    v <- paste0("shared with both peer labs", if (length(near)) paste0(" (near the cut-off: ", paste(near, collapse = ", "), ")") else " (secure)")
  } else v <- if (length(sh)) paste0("shared with ", sh, " only") else "neither"
  fu <- PEERS[vapply(PEERS, function(p) key_in(g(paste("vs", p)), -s), TRUE)]
  if (length(fu)) v <- paste0(v, "; peers go further (", paste(fu, collapse = ", "), ")")
  o$verdict <- v; o$`distinct (key vs both)` <- kb && length(sh) < 2
  o$`furthest along shared` <- kb && length(sh) == 2; o$`shared by both` <- length(sh) == 2 && !kb
  o$`MFTE vs DeepMind` <- NA; o$`MFTE vs OpenAI` <- NA
  if (F$tagger == "MAT" && !drop && F$mf != "" && F$mf %in% names(MF)) {
    Am <- series("Anthropic", "MFTE", F$mf)
    for (p in PEERS) o[[paste("MFTE vs", p)]] <- dd(series(p, "MFTE", F$mf)[[2]], Am[[2]])
  }
  o$`without announcements` <- drop
  as.data.frame(o, check.names = FALSE)
}
rows <- list()
for (drop in c(FALSE, TRUE)) for (F in FEATS) { r <- verdict(F, drop); if (!is.null(r)) rows[[length(rows) + 1]] <- r }
RT <- do.call(rbind, rows)
write_exact(RT, file.path(RES, "peer_lab_checks.csv"))

full <- RT[!RT$`without announcements`, ]; noann <- RT[RT$`without announcements`, ]
kn <- paste(noann$theme, noann$feature)
nt <- function(c, drop) nrow(series(c, "MAT", "AWL", drop))
L <- c("Peer-lab checks (peer_lab_checks.R; intervals per check E: CR2 with Anthropic's teams as clusters for Anthropic vs",
       "each peer, CR2 with every text its own cluster for each peer vs the reference; team jackknife for J). Values unrounded in peer_lab_checks.csv.", "",
       sprintf("Corpora: Anthropic %d, DeepMind %d, OpenAI %d (without announcements: Anthropic %d, DeepMind %d, OpenAI %d).",
               nt("Anthropic", FALSE), nt("DeepMind", FALSE), nt("OpenAI", FALSE), nt("Anthropic", TRUE),
               nt("DeepMind", TRUE), nt("OpenAI", TRUE)), "")
for (i in seq_len(nrow(full))) { r <- full[i, ]
  na <- noann$verdict[kn == paste(r$theme, r$feature)]
  L <- c(L, sprintf("  %-3s %-30s %-4s %-6s %+7.2f %+6.2f [%+.2f, %+.2f] %+6.2f [%+.2f, %+.2f] %+8.2f [%+.2f, %+.2f] %+8.2f [%+.2f, %+.2f]  %s%s",
    r$theme, substr(r$feature, 1, 30), r$tagger, r$reference, r$`theme d`, r$`vs DeepMind`, r$`vs DeepMind lo`, r$`vs DeepMind hi`,
    r$`vs OpenAI`, r$`vs OpenAI lo`, r$`vs OpenAI hi`, r$`DeepMind vs ref`, r$`DeepMind vs ref lo`, r$`DeepMind vs ref hi`,
    r$`OpenAI vs ref`, r$`OpenAI vs ref lo`, r$`OpenAI vs ref hi`, r$verdict,
    if (length(na) && na != r$verdict) paste0("  [", na, "]") else "")) }
L <- c(L, "", "THEMES: distinct from both peer labs (key against both, peers not sharing) | Anthropic furthest along a shared direction | shared with both peer labs; per feature and per construct")
for (t in unique(full$theme)) { gt <- full[full$theme == t, ]
  con <- ifelse(gt$feature %in% names(CON), CON[gt$feature], gt$feature); keep <- !is.na(con)
  cnt <- function(col) length(unique(con[keep][gt[[col]][keep]]))
  L <- c(L, sprintf("  theme %s: distinct %d/%d features, %d/%d constructs | furthest %d/%d features, %d/%d constructs | shared %d/%d features, %d/%d constructs",
    t, sum(gt$`distinct (key vs both)`), nrow(gt), cnt("distinct (key vs both)"), length(unique(con[keep])),
    sum(gt$`furthest along shared`), nrow(gt), cnt("furthest along shared"), length(unique(con[keep])),
    sum(gt$`shared by both`), nrow(gt), cnt("shared by both"), length(unique(con[keep])))) }
catg <- function(v) sub(" \\(.*$", "", sub(" J\\(.*$", "", sub(";.*$", "", v)))
ch <- c(); cg <- c()
for (i in seq_len(nrow(full))) { na <- noann$verdict[kn == paste(full$theme[i], full$feature[i])]
  if (length(na) && na != full$verdict[i]) { ch <- c(ch, paste(full$theme[i], full$feature[i]))
    if (catg(na) != catg(full$verdict[i])) cg <- c(cg, paste(full$theme[i], full$feature[i])) } }
L <- c(L, "", sprintf("ANNOUNCEMENTS: %d of %d verdicts change without the announcements: %s", length(ch), nrow(full), paste(ch, collapse = "; ")),
       sprintf("  of which %d change category: %s", length(cg), paste(cg, collapse = "; ")))
m <- full[!is.na(full$`MFTE vs OpenAI`), ]
ag <- sum(mapply(function(a1, b1, a2, b2, s) key_in(a1, s) == key_in(b1, s) & key_in(a2, s) == key_in(b2, s),
                 m$`vs DeepMind`, m$`MFTE vs DeepMind`, m$`vs OpenAI`, m$`MFTE vs OpenAI`, sign(m$`theme d`)))
L <- c(L, sprintf("TAGGERS: for the %d MAT features MFTE also counts, the key/not-key call against both peers agrees for %d.", nrow(m), ag))
writeLines(L, file.path(RES, "peer_lab_checks.txt")); cat(tail(L, 14), sep = "\n")
