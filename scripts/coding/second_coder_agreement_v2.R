# Agreement between the second coder (the version 2 sheets in analysis/4-coding/) and Claude's first-round codes, mapped to
# the short codes (2026-12-03). Same statistics as version 1 (irr: raw agreement, Cohen's kappa, Krippendorff's
# alpha), per scheme; "?" and empty rows count as undecided and are left out of the statistics, but reported.
# Claude's codes were made with the version 1 codebooks; every version 2 code is a merge of version 1 codes (the
# mapping below), so no recoding is needed - except for will: after its pilot (rows 1-74), will codebook 2.1 changed
# the boundaries, so Claude recoded rows 75-124 under it (codes_claude_will_v2_1.txt) and only those rows are compared.
# Likewise we codebook 2.1-2.2 (2026-12-05: transcript labels count as a cue for Q; a model's uncued I/we is X) moved
# boundaries before the we rows were coded, so Claude recoded rows 1-50 under it (codes_claude_we_v2_1.txt).
# Rows 1-50 were also used to write we codebooks 2.1-2.3, so they are the development set; rows 51-75, coded by
# both after the rules were frozen (codes_claude_we_test.txt), are the held-out test (the author's decision, 2026-12-05).
# Communication verbs the same way: codebook 2.1 was written on rows 1-50 (development); Claude recoded rows 1-75 under
# it (communication-verbs/codes_claude_comm_verbs_v2_1.txt), and rows 51-75 are the held-out test.
# Scope (2026-12-03): will, we and communication verbs, 50 rows each; imperatives and links are set aside.
# Output: analysis/4-coding/second_coder_agreement_v2.txt.
# Run from the repository root:  Rscript scripts/coding/second_coder_agreement_v2.R   (add --test to try it:
# Claude's mapped codes as the second coder, every 10th row changed, so agreement should be about 90%)

suppressMessages(library(irr))
TEST <- "--test" %in% commandArgs(trailingOnly = TRUE)
P <- "analysis/4-coding"   # the coded samples: one folder per feature
MAP <- list(                                       # version 1 code -> version 2 code
  will = c(S = "S", D = "D", R = "R", X = "X"),     # version 2.1 codes, no mapping
  we = c(F = "F", N = "N", Q = "Q", X = "X"),         # version 2.1-2.3 codes, no mapping
  imperatives = c(T = "T", P = "P", C = "C", Q = "Q", X = "X"),
  links = c(S = "S", X = "X", D = "D", P = "P", O = "O"),
  `communication verbs` = c(A = "A", B = "B", M = "M", O = "O", X = "X"))   # version 2.1 codes, no mapping

claude_txt <- function(path) {
  l <- readLines(path, encoding = "UTF-8"); l <- trimws(l[grepl("^[0-9]", l)])
  b <- strsplit(l, "[ \t]+"); setNames(vapply(b, `[`, "", 2), vapply(b, `[`, "", 1))
}
csv <- function(path) read.csv(path, fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE, check.names = FALSE,
                               colClasses = "character")
links <- csv(file.path(P, "links", "links_coded_by_claude.csv"))
cv <- claude_txt(file.path(P, "communication-verbs", "codes_claude_comm_verbs_v2_1.txt")); cv_ids <- names(cv)   # sheet order, rows 1-75
SHEETS <- list(
  list("will", "will-we/will_coding_sheet.csv", "your code (S/D/R/X/?)", claude_txt(file.path(P, "will-we", "codes_claude_will_v2_1.txt"))),
  list("we", "will-we/we_coding_sheet.csv", "your code (F/N/Q/X/?)", claude_txt(file.path(P, "will-we", "codes_claude_we_v2_1.txt")),
       "we, rows 1-50 (development set: the codebook was written on these rows)"),
  list("we", "will-we/we_coding_sheet.csv", "your code (F/N/Q/X/?)", claude_txt(file.path(P, "will-we", "codes_claude_we_test.txt")),
       "we, rows 51-75 (held-out test)"),
  list("imperatives", "imperatives/coding-sheet.csv", "your code (T/P/C/Q/X/?)", claude_txt(file.path(P, "imperatives", "codes_claude.txt"))),
  list("links", "links/coding-sheet.csv", "your code (S/X/D/P/O/?)", setNames(links[["Claude code"]], links$id)),
  list("communication verbs", "communication-verbs/coding-sheet.csv", "your code (A/B/M/O/X/?)", cv[cv_ids[1:50]],
       "communication verbs, rows 1-50 (development set; second coder: Gemini, an AI model, not human)"),
  list("communication verbs", "communication-verbs/coding-sheet.csv", "your code (A/B/M/O/X/?)", cv[cv_ids[51:75]],
       "communication verbs, rows 51-75 (held-out test; second coder: Gemini, an AI model, not human)"))

out <- c(sprintf("Agreement with Claude's codes, mapped to the short codes (irr %s; R %s.%s)%s", packageVersion("irr"),
                 R.version$major, R.version$minor, if (TEST) " - TEST MODE" else ""), "")
for (s in SHEETS) {
  name <- s[[1]]; label <- if (length(s) >= 5) s[[5]] else name; sh <- csv(file.path(P, s[[2]]))
  claude <- unname(MAP[[name]][s[[4]][sh$id]]); total <- sum(!is.na(claude))   # rows Claude coded
  if (TEST) { sh[[s[[3]]]] <- claude; i <- seq(10, nrow(sh), by = 10); alt <- unique(na.omit(claude))
    sh[[s[[3]]]][i] <- vapply(sh[[s[[3]]]][i], function(c) setdiff(alt, c)[1], "") }
  second <- toupper(substr(trimws(sh[[s[[3]]]]), 1, 1))
  unsure <- sum(second == "?" & !is.na(claude), na.rm = TRUE)
  ok <- !is.na(second) & second != "" & second != "?" & !is.na(claude)
  if (!any(ok)) { out <- c(out, sprintf("%s: not coded yet (%d rows to compare)", label, total)); next }
  r <- cbind(second[ok], claude[ok]); lv <- sort(unique(c(r)))
  k <- kappa2(r); a <- kripp.alpha(t(matrix(match(r, lv), ncol = 2)), method = "nominal")
  # 95% interval for kappa: percentile bootstrap over rows (2,000 resamples, fixed seed); reported, not a stopping rule
  set.seed(20261203)
  kb <- replicate(2000, { j <- sample(nrow(r), replace = TRUE); suppressWarnings(kappa2(r[j, , drop = FALSE])$value) })
  ci <- quantile(kb, c(0.025, 0.975), na.rm = TRUE)
  if (all(r[, 1] == r[, 2])) {   # every resample agrees too, so the bootstrap interval says nothing: give an exact one
    out <- c(out, sprintf("%s: %d of %d rows compared (%d unsure, %d empty); all %d agree (95%% CI for agreement %.0f-100%%, exact)",
                          label, sum(ok), total, unsure, total - sum(ok) - unsure, sum(ok), 100 * 0.025^(1 / sum(ok))))
    next
  }
  out <- c(out, sprintf("%s: %d of %d rows compared (%d unsure, %d empty); agreement %.0f%%; Cohen's kappa %.2f [95%% CI %.2f, %.2f]; Krippendorff's alpha %.2f",
                        label, sum(ok), total, unsure, total - sum(ok) - unsure, 100 * mean(r[, 1] == r[, 2]), k$value,
                        ci[1], ci[2], a$value))
  d <- which(r[, 1] != r[, 2])
  if (length(d)) out <- c(out, sprintf("    id %s: second coder %s, Claude %s", sh$id[ok][d], r[d, 1], r[d, 2]))
}
if (!TEST) writeLines(out, file.path(P, "second_coder_agreement_v2.txt"))
cat(out, sep = "\n")
