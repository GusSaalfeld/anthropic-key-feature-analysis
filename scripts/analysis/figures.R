# Figures for the paper, drawn from the results files with ggplot2 (2026-12-02; replaces figures.py, same figures).
# Writes PNG (300 dpi, for the paper) and SVG to "key feature results/figures/":
#   fig1_chapter_features   Anthropic articles vs each comparison corpus on Batchelor & Smith's 22 features
#   fig2_replication        the chapter's d values against this study's MAT replication (SPR vs MICUSP)
#   fig3_dimensions         Biber's Dimension 1 (involved vs informational) and 4 (overt persuasion), every text of
#                           Anthropic, the student reports and the press releases
#   fig4_paired             each article against its own research paper on Dimensions 1 and 4
#   fig5_peer_lab           Anthropic against press releases and against Google DeepMind, 18 features
#   fig6_years              team means in 2024-25 and 2025-26 on Dimensions 1 and 2
# Beside each figure, <name>.csv holds the values it plots (checked by tests/test_outputs.R).
# Colours follow the corpus in every figure (validated categorical palette, light surface): Anthropic blue, press
# releases orange, student reports aqua, research papers yellow, DeepMind magenta; the earlier Anthropic year is a
# lighter step of Anthropic's blue with hollow markers. Each corpus also has its own marker shape and is labelled, so
# colour is never the only cue. Intervals: 95% cluster-robust intervals (key_features.R).
# Input: chapter_features.csv, all_features.csv (key_features.R), per_text_dimensions.csv (load_data.R).
# Run: Rscript analysis/figures.R

source("scripts/analysis/common.R"); suppressMessages(library(ggplot2))
OUT <- res("figures"); dir.create(OUT, showWarnings = FALSE)
INK <- "#1f1f1f"; INK2 <- "#6b6b6b"; GRID <- "#e6e6e6"; SHADE <- "#f4f4f4"
COL <- c(Anthropic = "#257de0", SPR = "#f47230", MICUSP = "#00b894", Papers = "#f2a600", DeepMind = "#ee7fac", "Anthropic 2024-25" = "#84b9f3")
SHAPE <- c(Anthropic = 21, SPR = 23, MICUSP = 22, Papers = 24, DeepMind = 25, "Anthropic 2024-25" = 1)
NAME <- c(Anthropic = "Anthropic research articles", SPR = "Science press releases", MICUSP = "Student science reports (MICUSP)",
          Papers = "Research papers (paired)", DeepMind = "Google DeepMind blog posts", "Anthropic 2024-25" = "Anthropic articles, 2024-25")
LABEL <- c(vb_public = "Public verbs", nn_all = "All nouns", nn_proper = "Proper nouns", word_length = "Word length",
           vb_comm = "Communication verbs", nn_common = "Common nouns", vb_past = "Past tense", tt_ratio = "Lexical diversity (TTR)",
           jj_time = "Time adjectives", sub_conj_cond = "Conditional clauses", jj_pred = "Predicative adjectives", vb_be = "Be as main verb",
           all_def_art = "Definite article", sub_conj_othr = "Other subordinators", vb_present = "Present tense", passive_all = "All passives",
           nn_place = "Place nouns", mod_all = "All modals", conj_advl = "Linking adverbials", passive_short = "Short passives",
           mod_necess = "Necessity modals", mod_pred = "Prediction modals")
theme_set(theme_minimal(base_size = 9) + theme(text = element_text(colour = INK), axis.text = element_text(colour = INK),
  axis.title = element_text(colour = INK2), panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(),
  panel.grid.major.x = element_line(colour = GRID, linewidth = 0.4), plot.title = element_text(face = "bold", size = 11),
  plot.title.position = "plot", plot.caption = element_text(colour = INK2, hjust = 0, size = 7.5), plot.caption.position = "plot",
  legend.position = "top", legend.justification = "left", legend.title = element_blank(), plot.background = element_rect(fill = "white", colour = NA)))
save <- function(p, name, w, h, data) {    # the figure, and the values it plots (name.csv beside it)
  ggsave(file.path(OUT, paste0(name, ".png")), p, width = w, height = h, dpi = 300, bg = "white")
  ggsave(file.path(OUT, paste0(name, ".svg")), p, width = w, height = h, bg = "white", device = svglite::svglite)
  write_exact(data, file.path(OUT, paste0(name, ".csv")))
}

ch <- read_res("chapter_features.csv"); af <- read_res("all_features.csv"); rownames(af) <- af$feature
dm <- read_pt("per_text_dimensions.csv")
rep_d <- ch$`MAT d (SPR vs MICUSP)`; their <- ch$`their d (SPR vs MICUSP)`
# features MAT does not separate (|d| < 0.3: "SPR and MICUSP do not differ (MAT)", the rule of key_features.R)
NOT_REPLICATED <- ch$`their feature`[abs(rep_d) < 0.3]

# ---- Figure 1 ---------------------------------------------------------------------------------------------------
lab1 <- paste0(LABEL[ch$`their feature`], ifelse(ch$`their feature` %in% NOT_REPLICATED, " †", ""))   # chapter order
f1 <- do.call(rbind, lapply(c("SPR", "MICUSP", "Papers"), function(c) { col <- paste("d Anthropic vs", c)
  data.frame(corpus = c, feature = factor(lab1, levels = rev(lab1)), `MAT feature` = ch$`MAT feature`,
             check.names = FALSE, d = af[ch$`MAT feature`, col],
             lo = af[ch$`MAT feature`, paste(col, "CI low")], hi = af[ch$`MAT feature`, paste(col, "CI high")]) }))
f1$corpus <- factor(f1$corpus, levels = c("SPR", "MICUSP", "Papers"))
dodge <- position_dodge(width = 0.6)
p <- ggplot(f1, aes(d, feature, colour = corpus, fill = corpus, shape = corpus)) +
  annotate("rect", xmin = -KEY, xmax = KEY, ymin = -Inf, ymax = Inf, fill = SHADE) + geom_vline(xintercept = 0, colour = INK2, linewidth = 0.4) +
  geom_errorbar(aes(xmin = lo, xmax = hi), width = 0, orientation = "y", linewidth = 0.6, position = dodge) +
  geom_point(size = 2.2, colour = "white", stroke = 0.6, position = dodge) +
  scale_colour_manual(values = COL) +
  scale_fill_manual(values = COL, labels = function(x) paste0("vs ", tolower(substr(NAME[x], 1, 1)), substring(NAME[x], 2))) +
  scale_shape_manual(values = SHAPE, labels = function(x) paste0("vs ", tolower(substr(NAME[x], 1, 1)), substring(NAME[x], 2))) +
  guides(colour = "none") +
  labs(title = "Anthropic articles on Batchelor & Smith's 22 key features", y = NULL,
       x = "Cohen's d  (left: less frequent in Anthropic articles; right: more frequent)",
       caption = paste("† does not separate press releases from student reports under MAT (no replication). Bars: 95% cluster-robust",
                       "intervals.\nShaded: not key (|d| < 0.5). Features in the chapter's order (Figure 8.1)."))
save(p, "fig1_chapter_features", 7.2, 8.2, transform(f1, feature = as.character(feature)))

# ---- Figure 2 ---------------------------------------------------------------------------------------------------
f2d <- data.frame(their = their, ours = rep_d, lab = ifelse(ch$`their feature` %in% NOT_REPLICATED, LABEL[ch$`their feature`], NA))
p <- ggplot(f2d, aes(their, ours)) + geom_abline(colour = GRID, linewidth = 0.8) + geom_hline(yintercept = 0, colour = GRID) +
  geom_vline(xintercept = 0, colour = GRID) + geom_point(size = 2.4, colour = "#4a4a4a") +
  geom_text(aes(label = lab), hjust = -0.12, size = 2.6, colour = INK2, na.rm = TRUE) +
  annotate("text", x = -1.5, y = 1.45, hjust = 0, size = 2.8, colour = INK2,
           label = sprintf("r = %.2f; same direction for %d of %d features", cor(their, rep_d), sum(sign(their) == sign(rep_d)), length(their))) +
  coord_equal(xlim = c(-1.6, 1.6), ylim = c(-1.6, 1.6)) + theme(panel.grid.major = element_blank()) +
  labs(title = "Replication: press releases vs student reports", x = "Chapter's d (Biber Tagger, Figure 8.1)", y = "This study's d (MAT)")
save(p, "fig2_replication", 4.8, 4.6, cbind(`their feature` = ch$`their feature`, f2d))

# ---- Figure 3 ---------------------------------------------------------------------------------------------------
# the three core corpora only; top to bottom: Anthropic, student reports, press releases (a factor's last level is drawn on top)
ORDER <- c("SPR", "MICUSP", "Anthropic")
f3 <- dm[dm$corpus %in% ORDER, ]
f3 <- rbind(data.frame(corpus = f3$corpus, dim = "Dimension 1", v = f3$Dimension1),
            data.frame(corpus = f3$corpus, dim = "Dimension 4", v = f3$Dimension4))
ylab <- setNames(sprintf("%s\n(n = %s)", NAME[ORDER], format(as.numeric(table(dm$corpus)[ORDER]), big.mark = ",", trim = TRUE)), ORDER)
f3$corpus <- factor(f3$corpus, levels = ORDER)
mn <- aggregate(v ~ corpus + dim, f3, mean)
DIM_TITLE <- c("Dimension 1" = "Dimension 1: Involved vs informational", "Dimension 4" = "Dimension 4: Overt persuasion")
POLES <- data.frame(dim = rep(names(DIM_TITLE), each = 2), x = rep(c(-Inf, Inf), 2), hjust = rep(c(-0.02, 1.02), 2),
                    label = c("← more informational", "more involved →", "← less persuasion", "more persuasion →"))
set.seed(1)
p <- ggplot(f3, aes(v, corpus)) +
  geom_jitter(aes(colour = corpus, alpha = corpus == "SPR"), height = 0.28, width = 0, size = 0.9, stroke = 0) +
  geom_errorbar(data = mn, aes(xmin = v, xmax = v), width = 0.76, orientation = "y", linewidth = 0.9, colour = INK) +
  geom_text(data = mn, aes(label = sprintf("%.1f", v)), nudge_y = 0.48, size = 2.6, colour = INK) +
  geom_text(data = POLES, aes(x = x, y = 0.32, label = label, hjust = hjust), size = 2.7, colour = INK2, inherit.aes = FALSE) +
  facet_wrap(~dim, scales = "free_x", labeller = as_labeller(DIM_TITLE)) +
  scale_colour_manual(values = COL, guide = "none") +
  scale_alpha_manual(values = c(`FALSE` = 0.55, `TRUE` = 0.25), guide = "none") +
  scale_y_discrete(labels = ylab, expand = expansion(add = c(0.75, 0.6))) +
  labs(title = "Biber's dimensions: every text, with corpus means", x = "Dimension score (MAT 1.3.3)", y = NULL) +
  theme(strip.text = element_text(face = "bold", hjust = 0, size = 10), panel.spacing.x = unit(2.2, "lines"))
save(p, "fig3_dimensions", 8.8, 4.2, transform(mn, corpus = as.character(corpus)))

# ---- Figure 4 ---------------------------------------------------------------------------------------------------
A <- dm[dm$corpus == "Anthropic", ]; Pp <- dm[dm$corpus == "Papers", ]; common <- intersect(A$Filename, Pp$Filename)
T4 <- c(Dimension1 = "Dimension 1 (higher = more involved)", Dimension4 = "Dimension 4 (higher = more overtly persuasive)")
f4 <- do.call(rbind, lapply(names(T4), function(k) {
  a <- A[[k]][match(common, A$Filename)]; p_ <- Pp[[k]][match(common, Pp$Filename)]
  data.frame(dim = sprintf("%s\narticle higher in %d of %d pairs", T4[[k]], sum(a > p_), length(common)), pair = rep(common, 2),
             side = factor(rep(c("Research paper", "Anthropic article"), each = length(common)), levels = c("Research paper", "Anthropic article")),
             corpus = rep(c("Papers", "Anthropic"), each = length(common)), v = c(p_, a)) }))
m4 <- aggregate(v ~ dim + side, f4, mean)
p <- ggplot(f4, aes(side, v)) + geom_line(aes(group = pair), colour = "#c9c9c9", linewidth = 0.4) +
  geom_point(aes(fill = corpus, shape = corpus), colour = "white", size = 2.3, stroke = 0.6) +
  geom_line(data = m4, aes(group = 1), colour = INK, linewidth = 0.9) +
  geom_text(data = m4, aes(label = sprintf("mean %.1f", v), hjust = ifelse(side == "Research paper", 1.25, -0.25)), size = 2.6) +
  facet_wrap(~dim, scales = "free_y") + scale_fill_manual(values = COL, guide = "none") + scale_shape_manual(values = SHAPE, guide = "none") +
  labs(title = sprintf("Each article against the research paper it accompanies (%d pairs)", length(common)), x = NULL, y = NULL) +
  theme(strip.text = element_text(face = "bold", hjust = 0, size = 9), panel.grid.major.x = element_blank(), panel.grid.major.y = element_line(colour = GRID, linewidth = 0.4))
save(p, "fig4_paired", 8.4, 4.2, transform(f4, side = as.character(side)))

# ---- Figure 5 ---------------------------------------------------------------------------------------------------
FEAT5 <- c(FPP1 = "First-person pronouns", "[CONT]" = "Contractions", RB = "Adverbs", PIT = "Pronoun it", VBD = "Past tense",
           "[BEMA]" = "Be as main verb", PRED = "Predicative adjectives", XX0 = "Negation", THVC = "That-clauses after verbs",
           COND = "Conditional clauses", "POMD+NEMD+PRMD" = "All modals", "[PASS]+[BYPA]" = "All passives", PIN = "Prepositions",
           NN = "Nouns", JJ = "Attributive adjectives", PHC = "Phrasal coordination", "[PRESP]" = "Present-participle clauses", AWL = "Word length")
f5 <- do.call(rbind, lapply(c("SPR", "DeepMind"), function(c) { col <- paste("d Anthropic vs", c)
  data.frame(corpus = c, feature = factor(FEAT5, levels = rev(FEAT5)), `MAT feature` = names(FEAT5), check.names = FALSE,
             d = af[names(FEAT5), col],
             lo = af[names(FEAT5), paste(col, "CI low")], hi = af[names(FEAT5), paste(col, "CI high")]) }))
f5$corpus <- factor(f5$corpus, levels = c("SPR", "DeepMind"))
lab5 <- c(SPR = "Anthropic vs science press releases", DeepMind = "Anthropic vs Google DeepMind blog posts")
p <- ggplot(f5, aes(d, feature, fill = corpus, shape = corpus, colour = corpus)) +
  annotate("rect", xmin = -KEY, xmax = KEY, ymin = -Inf, ymax = Inf, fill = SHADE) + geom_vline(xintercept = 0, colour = INK2, linewidth = 0.4) +
  geom_errorbar(aes(xmin = lo, xmax = hi), width = 0, orientation = "y", linewidth = 0.6, position = position_dodge(width = 0.5)) +
  geom_point(size = 2.2, colour = "white", stroke = 0.6, position = position_dodge(width = 0.5)) +
  scale_fill_manual(values = COL, labels = lab5) + scale_shape_manual(values = SHAPE, labels = lab5) + scale_colour_manual(values = COL, guide = "none") +
  labs(title = "What is Anthropic's own: against press releases and a peer AI lab", y = NULL,
       x = "Cohen's d  (right: more frequent in Anthropic articles)",
       caption = "Bars: 95% cluster-robust intervals (Anthropic's 7 research teams as clusters). Shaded: not key (|d| < 0.5).")
save(p, "fig5_peer_lab", 7.0, 6.4, transform(f5, feature = as.character(feature), corpus = as.character(corpus)))

# ---- Figure 6 ---------------------------------------------------------------------------------------------------
old <- dm[dm$corpus == "Anthropic 2024-25", ]; now <- dm[dm$corpus == "Anthropic", ]
teams <- sort(intersect(unique(old$team), unique(now$team)))
spread <- function(v, gap) {             # label positions at least `gap` apart, as close as possible to their points
  o <- order(v); p_ <- v[o]
  for (it in 1:200) { moved <- FALSE
    for (i in seq_along(p_)[-1]) if (p_[i] - p_[i - 1] < gap) { push <- (gap - (p_[i] - p_[i - 1])) / 2; p_[i - 1] <- p_[i - 1] - push; p_[i] <- p_[i] + push; moved <- TRUE }
    if (!moved) break }
  out <- numeric(length(v)); out[o] <- p_; out
}
T6 <- c(Dimension1 = "Dimension 1 (higher = more involved)", Dimension2 = "Dimension 2 (higher = more narrative)")
f6 <- do.call(rbind, lapply(names(T6), function(k) {
  o <- tapply(old[[k]], old$team, mean)[teams]; n <- tapply(now[[k]], now$team, mean)[teams]
  ys <- spread(n, (max(c(o, n)) - min(c(o, n))) * 0.075)
  data.frame(dim = T6[[k]], team = teams, o = o, n = n, ly = ys,
             lab = sprintf("%s (%d / %d)", tools::toTitleCase(teams), as.numeric(table(old$team)[teams]), as.numeric(table(now$team)[teams])))
}))
p <- ggplot(f6) + geom_segment(aes(x = 0, xend = 1, y = o, yend = n), colour = "#c9c9c9", linewidth = 0.5) +
  geom_point(aes(0, o), shape = 1, colour = "#2370cd", size = 2.2, stroke = 0.8) +
  geom_point(aes(1, n), shape = 21, fill = COL[["Anthropic"]], colour = "white", size = 2.4, stroke = 0.6) +
  geom_segment(aes(x = 1.02, xend = 1.09, y = n, yend = ly), colour = GRID, linewidth = 0.4) +
  geom_text(aes(1.11, ly, label = lab), hjust = 0, size = 2.5) + facet_wrap(~dim, scales = "free_y") +
  scale_x_continuous(breaks = c(0, 1), labels = c("2024-25", "2025-26"), limits = c(-0.15, 1.9)) +
  labs(title = "Team means in the two years (articles per team: earlier / later)", x = NULL, y = NULL) +
  theme(strip.text = element_text(face = "bold", hjust = 0, size = 9), panel.grid.major.x = element_blank(), panel.grid.major.y = element_line(colour = GRID, linewidth = 0.4))
save(p, "fig6_years", 8.8, 4.4, f6)
cat("figures written to", OUT, "\n")
