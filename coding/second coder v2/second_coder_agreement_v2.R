# Agreement between the second coder (the version 2 sheets in this folder) and Claude's first-round codes, mapped to
# the short codes (2026-12-03). Same statistics as version 1 (irr: raw agreement, Cohen's kappa, Krippendorff's
# alpha), per scheme; "?" and empty rows count as undecided and are left out of the statistics, but reported.
# Claude's codes were made with the version 1 codebooks; every version 2 code is a merge of version 1 codes (the
# mapping below), so no recoding is needed - except for will: after its pilot (rows 1-74), will codebook 2.1 changed
# the boundaries, so Claude recoded rows 75-124 under it (codes_claude_will_v2_1.txt) and only those rows are compared.
# Scope (2026-12-03): will, we and communication verbs, 50 rows each; imperatives and links are set aside.
# Output: second_coder_agreement_v2.txt (this folder).
# Run from the corpus root:  Rscript "coding/second coder v2/second_coder_agreement_v2.R"   (add --test to try it:
# Claude's mapped codes as the second coder, every 10th row changed, so agreement should be about 90%)

suppressMessages(library(irr))
TEST <- "--test" %in% commandArgs(trailingOnly = TRUE)
HERE <- "coding/second coder v2"; P <- "coding"
MAP <- list(                                       # version 1 code -> version 2 code
  will = c(S = "S", D = "D", R = "R", X = "X"),     # version 2.1 codes, no mapping
  we = c(A = "F", O = "F", N = "N", Q = "Q", X = "X"),
  imperatives = c(T = "T", P = "P", C = "C", Q = "Q", X = "X"),
  links = c(S = "S", X = "X", D = "D", P = "P", O = "O"),
  `communication verbs` = c(A = "A", B = "B", C = "M", D = "M", E = "O", F = "O", H = "O", G = "X"))

claude_txt <- function(path) {
  l <- readLines(path, encoding = "UTF-8"); l <- trimws(l[grepl("^[0-9]", l)])
  b <- strsplit(l, "[ \t]+"); setNames(vapply(b, `[`, "", 2), vapply(b, `[`, "", 1))
}
csv <- function(path) read.csv(path, fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE, check.names = FALSE,
                               colClasses = "character")
links <- csv(file.path(P, "links", "links_coded_by_claude.csv"))
verbs <- csv(file.path(P, "communication verbs coded sample.csv"))
ww_codes <- claude_txt(file.path(P, "will_we", "codes_claude.txt"))
SHEETS <- list(
  list("will", "will_coding_sheet.csv", "your code (S/D/R/X/?)", claude_txt(file.path(P, "will_we", "codes_claude_will_v2_1.txt"))),
  list("we", "we_coding_sheet.csv", "your code (F/N/Q/X/?)", ww_codes),
  list("imperatives", "imperatives_coding_sheet.csv", "your code (T/P/C/Q/X/?)", claude_txt(file.path(P, "imperatives", "codes_claude.txt"))),
  list("links", "links_coding_sheet.csv", "your code (S/X/D/P/O/?)", setNames(links[["Claude code"]], links$id)),
  list("communication verbs", "communication verbs coding sheet.csv", "your code (A/B/M/O/X/?)", setNames(verbs$code, verbs$id)))

out <- c(sprintf("Agreement with Claude's codes, mapped to the short codes (irr %s; R %s.%s)%s", packageVersion("irr"),
                 R.version$major, R.version$minor, if (TEST) " - TEST MODE" else ""), "")
for (s in SHEETS) {
  name <- s[[1]]; sh <- csv(file.path(HERE, s[[2]]))
  claude <- unname(MAP[[name]][s[[4]][sh$id]]); total <- nrow(sh)
  if (TEST) { sh[[s[[3]]]] <- claude; i <- seq(10, nrow(sh), by = 10); alt <- unique(na.omit(claude))
    sh[[s[[3]]]][i] <- vapply(sh[[s[[3]]]][i], function(c) setdiff(alt, c)[1], "") }
  second <- toupper(substr(trimws(sh[[s[[3]]]]), 1, 1))
  unsure <- sum(second == "?", na.rm = TRUE)
  ok <- !is.na(second) & second != "" & second != "?" & !is.na(claude)
  if (!any(ok)) { out <- c(out, sprintf("%s: not coded yet (%d rows)", name, total)); next }
  r <- cbind(second[ok], claude[ok]); lv <- sort(unique(c(r)))
  k <- kappa2(r); a <- kripp.alpha(t(matrix(match(r, lv), ncol = 2)), method = "nominal")
  # 95% interval for kappa: percentile bootstrap over rows (2,000 resamples, fixed seed); reported, not a stopping rule
  set.seed(20261203)
  kb <- replicate(2000, { j <- sample(nrow(r), replace = TRUE); suppressWarnings(kappa2(r[j, , drop = FALSE])$value) })
  ci <- quantile(kb, c(0.025, 0.975), na.rm = TRUE)
  out <- c(out, sprintf("%s: %d of %d rows compared (%d unsure, %d empty); agreement %.0f%%; Cohen's kappa %.2f [95%% CI %.2f, %.2f]; Krippendorff's alpha %.2f",
                        name, sum(ok), total, unsure, total - sum(ok) - unsure, 100 * mean(r[, 1] == r[, 2]), k$value,
                        ci[1], ci[2], a$value))
  d <- which(r[, 1] != r[, 2])
  if (length(d)) out <- c(out, sprintf("    id %s: second coder %s, Claude %s", sh$id[ok][d], r[d, 1], r[d, 2]))
}
if (!TEST) writeLines(out, file.path(HERE, "second_coder_agreement_v2.txt"))
cat(out, sep = "\n")
