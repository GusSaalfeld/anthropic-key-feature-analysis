# Agreement between the second coder (the blind sheets in this folder) and Claude's codes, with the irr package
# (Gamer et al.), replacing compare_second_coder.py's own kappa (2026-12-02):
#   raw agreement, Cohen's kappa (irr::kappa2, unweighted), Krippendorff's alpha (irr::kripp.alpha, nominal),
#   over the rows the second coder has coded, plus a list of the disagreements. The will/we sheet holds two coding
#   schemes (will: P/I/H/D/R/X; we: A/O/N/Q/X), so it is reported per feature: pooled, the two schemes could never
#   be confused with each other, which would inflate kappa. Rows left empty ("can't decide") are counted.
# Output: second_coder_agreement.txt (this folder).
# Run from the corpus root:  Rscript "coding/second coder/second_coder_agreement.R"
# Test without the second coding: add --test. Claude's own codes are used as the "second coder", with every
# 10th row changed to another code, so agreement should be about 90%. Nothing is written in test mode.

suppressMessages(library(irr))
TEST <- "--test" %in% commandArgs(trailingOnly = TRUE)
HERE <- "coding/second coder"; P <- "coding"

claude_txt <- function(path) {                    # "id code ..." lines, tab or space separated
  l <- readLines(path, encoding = "UTF-8"); l <- trimws(l[grepl("^[0-9]", l)])
  b <- strsplit(l, "[ \t]+"); setNames(vapply(b, `[`, "", 2), vapply(b, `[`, "", 1))
}
csv <- function(path) read.csv(path, fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE, check.names = FALSE,
                               colClasses = "character")
links <- csv(file.path(P, "links", "links_coded_by_claude.csv"))
ww <- csv(file.path(P, "will_we", "will_we_sample.csv")); ww_feature <- setNames(ww$feature, ww$id)   # will or we, by id
verbs <- csv(file.path(P, "communication verbs coded sample.csv"))
ww_codes <- claude_txt(file.path(P, "will_we", "codes_claude.txt"))
SHEETS <- list(
  list("will", "will_we_coding_sheet.csv", "code", ww_codes, "will"),
  list("we", "will_we_coding_sheet.csv", "code", ww_codes, "we"),
  list("imperatives", "imperatives_coding_sheet.csv", "your code (T/P/C/Q/X)",
       claude_txt(file.path(P, "imperatives", "codes_claude.txt"))),
  list("links", "links_coding_sheet.csv", "your code (S/X/D/P/O)", setNames(links[["Claude code"]], links$id)),
  list("communication verbs", "communication verbs coding sheet.csv", "code", setNames(verbs$code, verbs$id)))

out <- c(sprintf("Agreement with Claude's codes (irr %s; R %s.%s)%s", packageVersion("irr"), R.version$major,
                 R.version$minor, if (TEST) " - TEST MODE: Claude's codes with every 10th row changed" else ""), "")
for (s in SHEETS) {
  name <- s[[1]]; sh <- csv(file.path(HERE, s[[2]])); claude <- s[[4]]
  if (length(s) > 4) sh <- sh[ww_feature[sh$id] %in% s[[5]], ]           # one feature of the will/we sheet
  total <- nrow(sh)
  if (TEST) {
    sh[[s[[3]]]] <- claude[sh$id]
    i <- seq(10, nrow(sh), by = 10); alt <- unique(na.omit(claude))
    sh[[s[[3]]]][i] <- vapply(sh[[s[[3]]]][i], function(c) setdiff(alt, c)[1], "")
  }
  sh$second <- toupper(substr(trimws(sh[[s[[3]]]]), 1, 1))
  sh <- sh[!is.na(sh$second) & sh$second != "", ]
  if (!nrow(sh)) { out <- c(out, sprintf("%s: not coded yet (%d rows)", name, total)); next }
  sh$claude <- claude[sh$id]
  sh <- sh[!is.na(sh$claude), ]
  r <- cbind(sh$second, sh$claude)
  lv <- sort(unique(c(r)))                        # kripp.alpha needs numbers: one number per code
  k <- kappa2(r); a <- kripp.alpha(t(matrix(match(r, lv), ncol = 2)), method = "nominal")
  out <- c(out, sprintf("%s: %d of %d rows coded (%d left undecided); agreement %.0f%%; Cohen's kappa %.2f; Krippendorff's alpha %.2f",
                        name, nrow(sh), total, total - nrow(sh), 100 * mean(sh$second == sh$claude), k$value, a$value))
  d <- sh[sh$second != sh$claude, ]
  if (nrow(d)) out <- c(out, sprintf("    id %s: second coder %s, Claude %s", d$id, d$second, d$claude))
}
if (!TEST) writeLines(out, file.path(HERE, "second_coder_agreement.txt"))
cat(out, sep = "\n")
