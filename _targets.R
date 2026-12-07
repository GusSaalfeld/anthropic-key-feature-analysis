# The analysis pipeline, with the targets package (Landau 2021, JOSS) - R only since 2026-12-02.
# It records which script needs which inputs and outputs, so that after any change only the steps it affects are
# rerun, in the right order. Run from the corpus root, in R:
#     targets::tar_make()            # run everything that is out of date
#     targets::tar_outdated()        # list what would rerun
#     targets::tar_visnetwork()      # draw the pipeline (needs the visNetwork package)
# or from a terminal:  Rscript -e "targets::tar_make()"
# Upstream steps, run by hand and tracked here as input files (REPRODUCING.md): collecting and extracting the texts
# (Python, scripts/collect/), MAT (a Windows program), MFTE (WSL, scripts/mfte/run_*.sh). Frozen checks:
# scripts/frozen/README.md. Where every file lives: scripts/analysis/paths.R.
#
# Two starting points:
#   full (default)        from the texts and the taggers' output: needs the texts and tagged files, which are not
#                         shared (WITHHELD.md); rebuilds the per-text tables and lexical diversity
#   FROM_TABLES=1         from the shared per-text tables (analysis/data/per_text_*.csv) and
#                         lexical_diversity_R.csv: everything after load_data.R, which is the whole analysis.
#                         Use this on a fresh clone:  FROM_TABLES=1 Rscript -e "targets::tar_make()"
#                         (in PowerShell: $env:FROM_TABLES = "1"; Rscript -e "targets::tar_make()")

library(targets)
FROM_TABLES <- identical(Sys.getenv("FROM_TABLES"), "1")

# ... = upstream targets, named only to set the order. Every script is R now; the python branch is unused but kept,
# because changing this function would make targets rerun everything, including the 3.6-hour lexical diversity step.
run <- function(script, outputs, ...) {
  exe <- if (grepl("\\.R$", script)) file.path(R.home("bin"), "Rscript") else "python"
  status <- system2(exe, shQuote(script))
  if (status != 0) stop(script, " failed (exit ", status, ")")
  missing <- outputs[!file.exists(outputs)]
  if (length(missing)) stop(script, " did not write: ", paste(missing, collapse = ", "))
  outputs
}
source("scripts/analysis/paths.R")
R <- function(...) res(...)
files <- function(...) { f <- Sys.glob(c(...)); if (!length(f)) stop("no input files: ", paste(c(...), collapse = " ")); f }
src <- function(name, path) tar_target_raw(name, path, format = "file")
# input targets search for files every run (cue "always"), so new files are seen; what depends on them reruns only
# if the set of files or their contents changed
ALWAYS <- tar_cue(mode = "always")

PER_TEXT <- R(c("per_text_features.csv", "per_text_dimensions.csv", "per_text_zscores.csv", "per_text_mfte.csv"))

# ---- the per-text data: rebuilt from the texts and taggers (full), or read from the shared tables (FROM_TABLES) ----
data_steps <- if (FROM_TABLES) list(
  tar_target(lexdiv, R("lexical_diversity_R.csv"), format = "file"),
  tar_target(per_text, PER_TEXT, format = "file")
) else list(
  tar_target(mat_tagged, files("corpus/anthropic-2025-26/txt/*/ST_*/*.txt", "corpus/press-releases/*/ST_*/*.txt",
                               "corpus/student-reports/ST_*/*.txt", "corpus/peer-labs/*/txt/ST_*/*.txt",
                               "corpus/research-papers/txt/ST_*/*.txt", "corpus/extraction-check/trafilatura/*/ST_*/*.txt",
                               "corpus/anthropic-2024-25/txt/ST_*/*.txt"),
             format = "file", cue = ALWAYS),
  tar_target(mfte_out, files("corpus/tagger-output/mfte/*/Statistics/*.csv", "corpus/tagger-output/mfte/*/MFTE_Tagged/*.txt"),
             format = "file", cue = ALWAYS),
  tar_target(texts, files("corpus/anthropic-2025-26/txt/*/*.txt", "corpus/press-releases/*/*.txt", "corpus/student-reports/*.txt",
                          "corpus/peer-labs/*/txt/*.txt", "corpus/research-papers/txt/*.txt",
                          "corpus/extraction-check/body-only/*/*.txt", "corpus/extraction-check/trafilatura/*/*.txt",
                          "corpus/anthropic-2024-25/txt/*.txt"), format = "file", cue = ALWAYS),
  tar_target(manifest_2024, "corpus/anthropic-2024-25/reference-html/manifest.csv", format = "file"),
  src("s_lexdiv", "scripts/analysis/lexical_diversity.R"), src("s_load", "scripts/analysis/load_data.R"),
  tar_target(lexdiv, run("scripts/analysis/lexical_diversity.R", R("lexical_diversity_R.csv"), s_lexdiv, texts), format = "file"),
  tar_target(per_text, run("scripts/analysis/load_data.R", PER_TEXT, s_common, s_load, mat_out, mat_tagged, mfte_out, lexdiv, manifest_2024),
             format = "file")
)

# Steps that need files the public repository does not contain: the excerpts need MAT's tagged texts; the coded
# samples quote the corpora. On a clone they are left out (their last outputs are in the repository or listed as withheld).
TAGGED_TEXTS <- length(Sys.glob("corpus/anthropic-2025-26/txt/*/MAT_*/*_MAT.txt")) > 0
CODED <- all(file.exists(file.path(CODING, c("will-we/will_we_sample.csv", "communication-verbs/coded-sample.csv"))))
optional_steps <- c(
  if (TAGGED_TEXTS) list(
    tar_target(excerpts, run("scripts/analysis/theme_excerpts.R", R("theme-excerpts.md"), s_common, s_excerpts, per_text, key_features, data_files),
               format = "file")),
  if (CODED) list(
    tar_target(codes, files(file.path(CODING, c("will-we/*.csv", "will-we/codes_final.txt", "imperatives/imperatives_sample.csv",
                                                "communication-verbs/coded-sample.csv", "links/links_coded_by_claude.csv"))),
               format = "file", cue = ALWAYS),
    tar_target(coding_ci, run("scripts/analysis/coding_intervals.R", R("coding_intervals_R.txt"), codes, mat_out), format = "file")),
  # without the coded samples, the last coded shares (in the repository) are read as they are
  if (!CODED) list(tar_target(coding_ci, R("coding_intervals_R.txt"), format = "file")))

list(
  data_steps,
  # ---- inputs made outside the pipeline (all shared) -------------------------------------------------------
  tar_target(mat_out, files("corpus/anthropic-2025-26/txt/*/MAT_*/Statistics/*.csv", "corpus/press-releases/*/MAT_*/Statistics/*.csv",
                            "corpus/student-reports/MAT_*/Statistics/*.csv", "corpus/peer-labs/*/txt/MAT_*/Statistics/*.csv",
                            "corpus/research-papers/txt/MAT_*/Statistics/*.csv",
                            "corpus/extraction-check/trafilatura/*/MAT_*/Statistics/*.csv",
                            "corpus/anthropic-2024-25/txt/MAT_*/Statistics/*.csv"), format = "file", cue = ALWAYS),
  tar_target(announcements, R("announcements.csv"), format = "file"),
  tar_target(data_files, files(file.path(DATA, c("chapter_key_features.csv", "mfte_features.csv", "themes.csv"))), format = "file",
             cue = ALWAYS),
  tar_target(frozen_inputs, c(R("split_half.csv"), R("validation", "T3_length_windows.csv")), format = "file"),

  # ---- the scripts themselves (a change to one reruns what depends on it) ---------------------------------
  src("s_common", "scripts/analysis/common.R"), src("s_key", "scripts/analysis/key_features.R"), src("s_mfte", "scripts/analysis/mfte_features.R"), src("s_dims", "scripts/analysis/dimensions.R"),
  src("s_dims2", "scripts/analysis/dimensions_two_taggers.R"), src("s_tr", "scripts/analysis/team_robustness.R"), src("s_plc", "scripts/analysis/peer_lab_checks.R"),
  src("s_presp", "scripts/analysis/prespecified_checks.R"), src("s_traf", "scripts/analysis/trafilatura_check.R"), src("s_themes", "scripts/analysis/theme_tables.R"),
  src("s_fig", "scripts/analysis/figures.R"), src("s_tests", "scripts/tests/test_stats.R"),

  # ---- main analysis --------------------------------------------------------------------------------------
  tar_target(key_features, run("scripts/analysis/key_features.R", R(c("effect_sizes.csv", "all_features.csv", "key_features.txt",
                                                       "chapter_features.csv", "paired_article_vs_paper.csv", "multiplicity.csv")),
                               s_common, s_key, per_text, data_files), format = "file"),
  tar_target(mfte_features, run("scripts/analysis/mfte_features.R", R(c("mfte_all_features.csv", "mfte_report.txt")), s_common, s_mfte, per_text,
                                key_features, data_files), format = "file"),
  tar_target(dimensions, run("scripts/analysis/dimensions.R", R(c("dimensions.csv", "dimensions.txt")), s_common, s_dims, per_text), format = "file"),
  tar_target(dims_two, run("scripts/analysis/dimensions_two_taggers.R", R(c("dimensions_two_taggers.txt", "dimensions_two_taggers.csv",
                                                           "dimensions_anthropic_articles.csv")), s_common, s_dims2, per_text),
             format = "file"),

  # ---- checks ---------------------------------------------------------------------------------------------
  tar_target(team_rob, run("scripts/analysis/team_robustness.R", R(c("team_robustness.txt", "team_robustness.csv")), s_common, s_tr, per_text),
             format = "file"),
  tar_target(peer_lab, run("scripts/analysis/peer_lab_checks.R", R(c("peer_lab_checks.txt", "peer_lab_checks.csv")), s_common, s_plc, per_text,
                           announcements, data_files), format = "file"),
  tar_target(prespecified, run("scripts/analysis/prespecified_checks.R", R(c("prespecified_checks.txt", "prespecified_checks.csv")), s_common,
                               s_presp, per_text, data_files), format = "file"),
  tar_target(trafilatura, run("scripts/analysis/trafilatura_check.R", R(c("trafilatura_check.txt", "trafilatura_check.csv")), s_common, s_traf,
                              per_text, key_features, data_files), format = "file"),

  # ---- tables, figures, document --------------------------------------------------------------------------
  # answers to the methodological critique of 2026-12-02: one register or several, overlap and ranking, themes in context
  src("s_teamvar", "scripts/analysis/team_variation.R"), src("s_overlap", "scripts/analysis/feature_overlap.R"), src("s_excerpts", "scripts/analysis/theme_excerpts.R"),
  tar_target(team_var, run("scripts/analysis/team_variation.R", R(c("team_variation.txt", "team_variation.csv", "team_variation_themes.csv",
                                                     "team_variation_dimensions.csv")), s_common, s_teamvar, per_text, key_features,
                           data_files), format = "file"),
  tar_target(overlap, run("scripts/analysis/feature_overlap.R", R(c("feature_overlap.txt", "feature_ranking.csv", "feature_correlations.csv")),
                          s_common, s_overlap, per_text, key_features, data_files), format = "file"),
  tar_target(theme_tables, run("scripts/analysis/theme_tables.R", R("theme-tables.md"), s_common, s_themes, key_features, mfte_features, team_rob,
                               data_files, frozen_inputs), format = "file"),
  tar_target(figures, run("scripts/analysis/figures.R", files(R("figures", "*.png")), s_common, s_fig, key_features, per_text), format = "file"),
  tar_target(tests, { s_tests; key_features; per_text; dimensions
                      testthat::test_file("scripts/tests/test_stats.R", reporter = "fail"); "scripts/tests/test_stats.R" }, format = "file"),
  tar_target(s_results, "misc/writing/results.qmd", format = "file"),
  tar_target(chapter_themes, file.path(DATA, "chapter_themes.csv"), format = "file"),
  tar_target(results_doc, {          # rendered after the steps that write its inputs; QUARTO_PATH may point to quarto.exe
      s_results; s_common; key_features; mfte_features; dimensions; peer_lab; trafilatura; team_rob; tests
      figures; coding_ci; chapter_themes; data_files; per_text
      q <- Sys.getenv("QUARTO_PATH", "quarto")
      if (system2(q, c("render", shQuote("misc/writing/results.qmd"))) != 0) stop("quarto render failed")
      c("misc/writing/results.docx", "misc/writing/results.html", "misc/writing/results.md")
    }, format = "file"),
  # independent recomputation of every output, after everything is written (scripts/tests/test_outputs.R)
  tar_target(s_verify, "scripts/tests/test_outputs.R", format = "file"),
  tar_target(verify_outputs, { s_verify; results_doc; theme_tables; mfte_features; dims_two; prespecified; trafilatura; peer_lab
                               testthat::test_file("scripts/tests/test_outputs.R", reporter = "fail"); "scripts/tests/test_outputs.R" }, format = "file"),

  # ---- steps whose inputs are not shared: only where those files exist (WITHHELD.md) ------
  optional_steps
)
