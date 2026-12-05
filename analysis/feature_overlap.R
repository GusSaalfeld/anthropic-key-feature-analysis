# Overlapping features and the cut-off (2026-12-02; methodological critique, point 4).
#   1. Ranked lists: every tagger feature ranked by |d| against the press releases and the student reports, with its
#      mark - the cut-off of 0.5 as a reading aid, the strongest differences first.
#   2. Overlap: Spearman correlations between the theme features across the 110 Anthropic articles (does an article
#      high on one tend to be high on another?), the pairs that largely measure the same thing (|rho| >= 0.7), and
#      clusters of features that co-occur (average-linkage clustering on 1 - rho, cut where rho falls below 0.4),
#      compared with the intuitive themes.
#   3. The same correlations over the three corpora pooled (Anthropic, press releases, student reports), where the
#      register difference itself makes features co-vary.
# A factor analysis is not run: 110 texts are too few for ~45 features (Biber's 1988 analysis used 481 texts and 67
# features); the correlations and clusters are its descriptive counterpart.
# Input: per_text_features.csv, all_features.csv, data/themes.csv. Output: feature_overlap.txt, feature_ranking.csv,
# feature_correlations.csv.  Run: Rscript analysis/feature_overlap.R

source("analysis/common.R")
pt <- read_pt("per_text_features.csv"); A <- read_res("all_features.csv"); rownames(A) <- A$feature
tf <- setdiff(names(pt), c("corpus", "team", "Filename", "MATTR400", "MATTR100", "MTLD"))
L <- c("Feature overlap and ranking (feature_overlap.R).", "")

# 1. ranking
RK <- do.call(rbind, lapply(c("SPR", "MICUSP"), function(ref) {
  col <- paste("d Anthropic vs", ref)
  d <- A[tf, col]; o <- order(-abs(d))
  data.frame(reference = ref, rank = seq_along(o), feature = tf[o], d = d[o],
             mark = mark(d[o], A[tf[o], paste(col, "CI low")], A[tf[o], paste(col, "CI high")], A[tf[o], paste("delta Anthropic vs", ref)]))
}))
write_exact(RK, file.path(RES, "feature_ranking.csv"))
L <- c(L, "1. EVERY TAGGER FEATURE RANKED BY |d| (top 25; * robust, ~ key, blank not key; full list: feature_ranking.csv)")
for (ref in c("SPR", "MICUSP")) { r <- RK[RK$reference == ref, ][1:25, ]
  L <- c(L, sprintf("   vs %s: %s", ref, paste(sprintf("%d %s %s%s", r$rank, r$feature, f2(r$d), r$mark), collapse = "; "))) }

# 2. correlations among theme features within Anthropic
th <- read_data("themes.csv"); th <- th[th$theme %in% as.character(1:7) & !is.na(th$MAT) & th$MAT %in% tf, ]
th <- th[!duplicated(th$MAT), ]
key_any <- th$MAT[abs(A[th$MAT, "d Anthropic vs SPR"]) > KEY | abs(A[th$MAT, "d Anthropic vs MICUSP"]) > KEY]
lab <- setNames(sprintf("%s (%s)", th$label, th$theme), th$MAT)[key_any]
an <- pt[pt$corpus == "Anthropic", key_any]
rho <- cor(an, method = "spearman", use = "pairwise.complete.obs")
pairs <- which(upper.tri(rho) & abs(rho) >= 0.7, arr.ind = TRUE)
L <- c(L, "", sprintf("2. OVERLAP AMONG THE %d THEME FEATURES KEY AGAINST EITHER REFERENCE (Spearman rho across the 110 articles)", length(key_any)),
       sprintf("   median |rho| %.2f; pairs with |rho| >= 0.7 (largely the same measurement): %d", median(abs(rho[upper.tri(rho)])), nrow(pairs)))
for (k in seq_len(nrow(pairs))) L <- c(L, sprintf("     %s ~ %s: rho %+.2f", lab[pairs[k, 1]], lab[pairs[k, 2]], rho[pairs[k, 1], pairs[k, 2]]))
hc <- hclust(as.dist(1 - rho), method = "average"); cl <- cutree(hc, h = 1 - 0.4)
L <- c(L, "   Clusters of co-occurring features (average linkage, members correlate at rho >= 0.4 on average); theme in brackets:")
for (k in unique(cl[hc$order])) { m <- names(cl)[cl == k]; if (length(m) < 2) next
  L <- c(L, sprintf("     %s", paste(lab[m], collapse = ", "))) }
single <- names(cl)[cl %in% names(which(table(cl) == 1))]
L <- c(L, sprintf("     on their own: %s", paste(lab[single], collapse = ", ")))
themes_split <- vapply(unique(th$theme[th$MAT %in% key_any]), function(t) length(unique(cl[th$MAT[th$theme == t & th$MAT %in% key_any]])), 0)
L <- c(L, sprintf("   Themes spread over clusters (1 = the theme's features co-occur): %s",
                  paste(sprintf("theme %s: %d", names(themes_split), themes_split), collapse = ", ")))

# 3. pooled over the three corpora
po <- pt[pt$corpus %in% c("Anthropic", "SPR", "MICUSP"), key_any]
rp <- cor(po, method = "spearman", use = "pairwise.complete.obs")
pp <- which(upper.tri(rp) & abs(rp) >= 0.7, arr.ind = TRUE)
L <- c(L, "", "3. THE SAME, POOLED OVER ANTHROPIC, PRESS RELEASES AND STUDENT REPORTS (3,206 texts; register differences included)",
       sprintf("   median |rho| %.2f; pairs with |rho| >= 0.7: %d", median(abs(rp[upper.tri(rp)])), nrow(pp)))
for (k in seq_len(nrow(pp))) L <- c(L, sprintf("     %s ~ %s: rho %+.2f", lab[pp[k, 1]], lab[pp[k, 2]], rp[pp[k, 1], pp[k, 2]]))
CC <- data.frame(feature1 = rownames(rho)[row(rho)[upper.tri(rho)]], feature2 = colnames(rho)[col(rho)[upper.tri(rho)]],
                 `rho Anthropic` = rho[upper.tri(rho)], `rho pooled` = rp[upper.tri(rp)], check.names = FALSE)
write_exact(CC, file.path(RES, "feature_correlations.csv"))
L <- c(L, "", "Reading: features in one cluster are one piece of evidence, not several; a theme whose features fall into different",
       "clusters groups them by interpretation rather than by co-occurrence.")
writeLines(L, file.path(RES, "feature_overlap.txt")); cat(L, sep = "\n")
