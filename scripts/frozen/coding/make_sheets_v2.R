# Makes the version 2 coding sheets from the version 1 sheets (2026-12-03): the same rows in the same order; only the
# code column's header changes (the short codes) and every sheet gets a notes column. Run once, from the corpus root:
#   Rscript "coding/second coder v2/make_sheets_v2.R"      (refuses to overwrite a sheet that has codes in it)
V1 <- "coding/second coder"; V2 <- "coding/second coder v2"
# The version 1 will/we sheet is split into one sheet per codebook (will, we), each keeping its rows' random order.
SHEETS <- list(
  list("will_we_coding_sheet.csv", "code", "your code (S/D/R/X/?)", "will", "will_coding_sheet.csv"),
  list("will_we_coding_sheet.csv", "code", "your code (F/N/Q/X/?)", "we", "we_coding_sheet.csv"),
  list("imperatives_coding_sheet.csv", "your code (T/P/C/Q/X)", "your code (T/P/C/Q/X/?)"),
  list("links_coding_sheet.csv", "your code (S/X/D/P/O)", "your code (S/X/D/P/O/?)"),
  list("communication verbs coding sheet.csv", "code", "your code (A/B/M/O/X/?)"))
for (s in SHEETS) {
  out <- file.path(V2, if (length(s) > 3) s[[5]] else s[[1]])
  if (file.exists(out)) { o <- read.csv(out, fileEncoding = "UTF-8-BOM", colClasses = "character", check.names = FALSE)
    if (any(trimws(o[[s[[3]]]]) != "", na.rm = TRUE)) stop(out, " already has codes: not overwritten") }
  sh <- read.csv(file.path(V1, s[[1]]), fileEncoding = "UTF-8-BOM", colClasses = "character", check.names = FALSE)
  stopifnot(s[[2]] %in% names(sh))
  if (length(s) > 3) sh <- sh[sh$feature == s[[4]], ]
  names(sh)[names(sh) == s[[2]]] <- s[[3]]
  sh[[s[[3]]]] <- ""
  if (!"notes" %in% names(sh)) sh$notes <- ""
  write.csv(sh, out, row.names = FALSE, fileEncoding = "UTF-8")
}
cat("version 2 sheets written to", V2, "\n")
