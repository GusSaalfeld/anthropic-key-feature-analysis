# Variation within the register: do Anthropic's 7 research teams write one register, or sub-registers?
# (2026-12-02; methodological critique, point 3.) team_robustness.R asks whether one team carries a result; this asks
# whether the teams differ from each other.
#   1. Between-team share of variation for every tagger feature and dimension: ICC(1) from a one-way ANOVA (the share
#      of a feature's variance that lies between teams), and eta squared.
#   2. Each team against the rest of Anthropic: d (chapter formula; positive = more in the team) for every tagger
#      feature; key features per team. Teams are small (Interpretability 5 articles, Societal Impacts 9), so these are
#      descriptive: no intervals.
#   3. One voice? For every theme feature key against the press releases or the student reports, in how many of the 7
#      teams it is key in the same direction against that corpus.
#   4. Biber's dimensions by team: means, eta squared, and a figure of every article (fig7_teams).
# Input: per_text_features.csv, per_text_dimensions.csv (load_data.R), all_features.csv, data/themes.csv.
# Output: team_variation.txt and .csv; figures/fig7_teams.png/.svg/.csv.  Run: Rscript analysis/team_variation.R

source("analysis/common.R"); suppressMessages(library(ggplot2))
pt <- read_pt("per_text_features.csv"); dm <- read_pt("per_text_dimensions.csv"); A <- read_res("all_features.csv")
rownames(A) <- A$feature
an <- pt[pt$corpus == "Anthropic", ]; ad <- dm[dm$corpus == "Anthropic", ]
feats <- setdiff(names(pt), c("corpus", "team", "Filename", "MATTR400", "MATTR100", "MTLD"))
teams <- sort(unique(an$team)); size <- table(an$team)[teams]

icc <- function(x, g) {                       # ICC(1) and eta squared from the one-way ANOVA mean squares
  ok <- !is.na(x); x <- x[ok]; g <- factor(g[ok]); n <- length(x); k <- nlevels(g); sz <- table(g)
  ms <- summary(aov(x ~ g))[[1]][["Mean Sq"]]; ss <- summary(aov(x ~ g))[[1]][["Sum Sq"]]
  k0 <- (n - sum(sz^2) / n) / (k - 1)
  c(icc = max(0, (ms[1] - ms[2]) / (ms[1] + (k0 - 1) * ms[2])), eta2 = ss[1] / sum(ss))
}
V <- data.frame(feature = feats, t(vapply(feats, function(f) icc(an[[f]], an$team), c(icc = 0, eta2 = 0))), check.names = FALSE)
for (t in teams) V[[paste("d", t, "vs rest")]] <- vapply(feats, function(f) dfun(an[[f]][an$team != t], an[[f]][an$team == t]), 0)

# one voice: each theme feature, key against SPR or MICUSP, recomputed team by team
th <- read_data("themes.csv"); th <- th[th$theme %in% as.character(1:7) & !is.na(th$MAT) & th$MAT %in% feats, ]
th <- th[!duplicated(th$MAT), ]
OV <- do.call(rbind, lapply(seq_len(nrow(th)), function(i) {
  f <- th$MAT[i]; do.call(rbind, lapply(c("SPR", "MICUSP"), function(ref) {
    d_all <- A[f, paste("d Anthropic vs", ref)]
    if (is.na(d_all) || abs(d_all) <= KEY) return(NULL)
    dt <- vapply(teams, function(t) dfun(pt[[f]][pt$corpus == ref], an[[f]][an$team == t]), 0)
    data.frame(theme = th$theme[i], feature = th$label[i], MAT = f, reference = ref, `d all` = d_all,
               `teams key, same direction` = sum(key_in(dt, sign(d_all))), `teams opposite direction` = sum(sign(dt) != sign(d_all)),
               `team d min` = min(dt), `team d max` = max(dt), check.names = FALSE)
  }))
}))

DIMS <- paste0("Dimension", 1:6)
DV <- data.frame(dimension = DIMS, label = DIM_LABELS, t(vapply(DIMS, function(k) icc(ad[[k]], ad$team), c(icc = 0, eta2 = 0))), check.names = FALSE)
for (t in teams) DV[[paste(t, "mean")]] <- vapply(DIMS, function(k) mean(ad[[k]][ad$team == t]), 0)

write_exact(V, file.path(RES, "team_variation.csv"))
write_exact(OV, file.path(RES, "team_variation_themes.csv"))
write_exact(DV, file.path(RES, "team_variation_dimensions.csv"))

L <- c("Variation within the register: Anthropic's 7 research teams (team_variation.R).",
       paste0("Articles per team: ", paste(sprintf("%s %d", teams, size), collapse = ", "), "."),
       "ICC(1) = share of a feature's variance that lies between teams (0 = teams alike); eta2 = share explained by team.", "",
       "1. HOW MUCH THE TEAMS DIFFER, tagger features (ICC(1))",
       sprintf("   median %.2f; %d of %d features above 0.20, %d above 0.40", median(V$icc), sum(V$icc > 0.2), nrow(V), sum(V$icc > 0.4)),
       paste0("   most team-dependent: ", paste(sprintf("%s %.2f", V$feature[order(-V$icc)][1:10], sort(V$icc, decreasing = TRUE)[1:10]), collapse = ", ")))
L <- c(L, "", "2. EACH TEAM AGAINST THE REST OF ANTHROPIC (key = |d| > 0.5; descriptive, small teams)")
for (t in teams) { d <- V[[paste("d", t, "vs rest")]]; k <- order(-abs(d))[1:6]
  L <- c(L, sprintf("   %-18s (%2d) %2d key features; strongest: %s", t, size[[t]], sum(abs(d) > KEY, na.rm = TRUE),
                    paste(sprintf("%s %s", V$feature[k], f2(d[k])), collapse = ", "))) }
L <- c(L, "", "3. ONE VOICE? Theme features key against a reference corpus, recomputed for each team",
       "   (teams key in the same direction | teams in the opposite direction | range of the teams' d)")
for (i in seq_len(nrow(OV))) L <- c(L, sprintf("   %-2s %-30s vs %-6s d %s: %d of 7 teams key, %d opposite  [%s .. %s]", OV$theme[i],
  substr(OV$feature[i], 1, 30), OV$reference[i], f2(OV$`d all`[i]), OV$`teams key, same direction`[i], OV$`teams opposite direction`[i],
  f2(OV$`team d min`[i]), f2(OV$`team d max`[i])))
L <- c(L, sprintf("   Summary: %d of %d theme-feature comparisons are key in at least 5 of the 7 teams; %d are key in 2 teams or fewer;",
                  sum(OV$`teams key, same direction` >= 5), nrow(OV), sum(OV$`teams key, same direction` <= 2)),
       sprintf("   %d have at least one team in the opposite direction.", sum(OV$`teams opposite direction` > 0)),
       "", "4. BIBER'S DIMENSIONS BY TEAM (means; ICC(1), eta2)")
for (i in seq_len(nrow(DV))) L <- c(L, sprintf("   %-11s %-26s ICC %.2f eta2 %.2f | %s", DV$dimension[i], DV$label[i], DV$icc[i], DV$eta2[i],
  paste(sprintf("%s %+.1f", substr(teams, 1, 12), unlist(DV[i, paste(teams, "mean")])), collapse = ", ")))
writeLines(L, file.path(RES, "team_variation.txt")); cat(L, sep = "\n")

# figure: every article's Dimension 1 and 4 score by team, with the team mean
fd <- rbind(data.frame(team = ad$team, dim = "Dimension 1 (higher = more involved)", v = ad$Dimension1),
            data.frame(team = ad$team, dim = "Dimension 4 (higher = more overtly persuasive)", v = ad$Dimension4))
fd$team <- factor(tools::toTitleCase(fd$team), levels = rev(tools::toTitleCase(teams)))
mn <- aggregate(v ~ team + dim, fd, mean)
set.seed(1)
p <- ggplot(fd, aes(v, team)) + geom_jitter(height = 0.2, width = 0, size = 1.4, colour = "#257de0", alpha = 0.6) +
  geom_errorbar(data = mn, aes(xmin = v, xmax = v), width = 0.6, orientation = "y", linewidth = 0.9, colour = "#1f1f1f") +
  facet_wrap(~dim, scales = "free_x") + theme_minimal(base_size = 9) +
  theme(strip.text = element_text(face = "bold", hjust = 0), panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(),
        plot.title = element_text(face = "bold"), plot.title.position = "plot", plot.background = element_rect(fill = "white", colour = NA)) +
  labs(title = "Anthropic's research teams on Biber's Dimensions 1 and 4 (every article, with team means)", x = NULL,
       y = sprintf("team (articles: %s)", paste(rev(size), collapse = ", ")))
dir.create(file.path(RES, "figures"), showWarnings = FALSE)
ggsave(file.path(RES, "figures", "fig7_teams.png"), p, width = 8.4, height = 4.2, dpi = 300, bg = "white")
ggsave(file.path(RES, "figures", "fig7_teams.svg"), p, width = 8.4, height = 4.2, bg = "white", device = svglite::svglite)
write_exact(transform(mn, team = as.character(team)), file.path(RES, "figures", "fig7_teams.csv"))
