# Where the study's files live (the repository layout of 2026-12-05). Every path is from the repository root.
# Sourced by common.R, _targets.R and both test files, so that a file moves by changing one line here.

# ---- the corpora (texts are not shared; each folder also holds MAT's output for its texts) -----------------------
CORPUS <- c(
  anthropic   = "corpus/anthropic-2025-26/txt",       # one folder per research team
  earlier     = "corpus/anthropic-2024-25",           # the earlier year, 27 Nov 2024 - 26 Nov 2025 (texts in txt/)
  spr         = "corpus/press-releases/sample",       # the 2,943 science press releases (SPR)
  spr_ai      = "corpus/press-releases/ai-topic",     # 460 press releases about AI (topic check)
  spr_raw     = "corpus/press-releases/uncleaned",    # the sample before cleaning (check)
  micusp      = "corpus/student-reports",             # the 153 MICUSP student science reports
  papers      = "corpus/research-papers/txt",         # the 20 papers paired with their articles
  deepmind    = "corpus/peer-labs/deepmind/txt",
  openai      = "corpus/peer-labs/openai/txt",
  body_only   = "corpus/extraction-check/body-only",  # texts without headings and captions (check A)
  trafilatura = "corpus/extraction-check/trafilatura",  # a second text extraction (check D)
  mfte        = "corpus/tagger-output/mfte")          # MFTE's output for every corpus

# ---- the analysis --------------------------------------------------------------------------------------------
DATA <- "analysis/data"             # the per-text tables and the hand-made inputs
CODING <- "analysis/4-coding"       # the coded samples

# Each output file of the pipeline and the folder it is written to
OUT_FOLDERS <- list(
  "analysis/1-core" = c("effect_sizes.csv", "all_features.csv", "key_features.txt", "chapter_features.csv",
                        "mfte_all_features.csv", "mfte_report.txt", "dimensions.csv", "dimensions.txt",
                        "dimensions_two_taggers.txt", "dimensions_two_taggers.csv", "dimensions_anthropic_articles.csv",
                        "theme-tables.md", "theme-excerpts.md", "themes.md", "figures"),
  "analysis/2-supporting/peer-labs" = c("peer_lab_checks.txt", "peer_lab_checks.csv", "prespecified_checks.txt",
                                        "prespecified_checks.csv", "announcements.csv"),
  "analysis/2-supporting/research-papers" = c("paired_article_vs_paper.csv"),
  "analysis/3-robustness" = c("multiplicity.csv", "team_robustness.txt", "team_robustness.csv", "team_variation.txt",
                              "team_variation.csv", "team_variation_themes.csv", "team_variation_dimensions.csv",
                              "feature_overlap.txt", "feature_ranking.csv", "feature_correlations.csv",
                              "trafilatura_check.txt", "trafilatura_check.csv", "split_half.csv", "validation"),
  "analysis/4-coding" = c("coding_intervals_R.txt"),
  "analysis/data" = c("per_text_features.csv", "per_text_dimensions.csv", "per_text_zscores.csv", "per_text_mfte.csv",
                      "lexical_diversity_R.csv"))
OUT_FOLDER <- unlist(lapply(names(OUT_FOLDERS), function(d) setNames(rep(d, length(OUT_FOLDERS[[d]])), OUT_FOLDERS[[d]])))

# res("key_features.txt") -> "analysis/1-core/key_features.txt"; res("figures", "fig1.png") for a file in a subfolder
res <- function(name, ...) {
  d <- OUT_FOLDER[name]
  if (anyNA(d)) stop("no folder is set for: ", paste(name[is.na(d)], collapse = ", "), " (scripts/analysis/paths.R)")
  file.path(unname(d), name, ...)
}
