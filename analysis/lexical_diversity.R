# Length-independent lexical diversity, the check that is not tagger output (since 2026-12-02 the feature itself
# is MAT's TTR). Computed with established packages instead of this study's own code:
#   MATTR400, MATTR100  quanteda.textstats::textstat_lexdiv(measure = "MATTR") (Benoit et al. 2018), moving-average
#                       type-token ratio (Covington & McFall 2010) over 400- and 100-word windows, as a percentage
#   MTLD                koRpus::MTLD (Michalke), measure of textual lexical diversity (McCarthy & Jarvis 2010),
#                       factor size 0.72, forwards and backwards (koRpus's default)
# Words: quanteda's word tokens, lower-cased, without punctuation, numbers, symbols or URLs.
# Texts under 400 words get no MATTR400 (as for MAT's TTR); texts under 50 words get no MTLD.
# Output: key feature results/lexical_diversity_R.csv (folder relative to the corpus root, Filename, words, measures)
# load_data.R reads it; a folder or text missing from it stops that script.
# Run from the corpus root: Rscript analysis/lexical_diversity.R

suppressMessages({ library(quanteda); library(quanteda.textstats); library(koRpus); library(koRpus.lang.en) })

teams <- c("alignment", "economics", "frontier red team", "interpretability", "societal impacts", "science", "engineering")
folders <- c(file.path("txt", teams), "comparison/eurekalert", "comparison/micusp", "comparison/papers/txt",
             "comparison/deepmind/txt", "comparison/openai/txt", "corpus 2024-25/txt",
             "comparison/eurekalert_raw", "comparison/eurekalert_ai",
             file.path("comparison/body_only", c("anthropic", "spr", "micusp")),
             file.path("comparison/trafilatura", c("anthropic", "deepmind", "openai")))
# the variant folders feed MFTE-based checks that use MATTR400 only: MTLD (slow) is not computed for them
no_mtld <- c("comparison/eurekalert_raw", "comparison/eurekalert_ai", file.path("comparison/body_only", c("anthropic", "spr", "micusp")))

rows <- list()
for (fo in folders) {
  files <- list.files(fo, pattern = "\\.txt$", full.names = TRUE)
  if (!length(files)) stop("no texts in ", fo)
  txt <- vapply(files, function(f) paste(readLines(f, encoding = "UTF-8", warn = FALSE), collapse = "\n"), "")
  toks <- quanteda::tokens_tolower(quanteda::tokens(txt, remove_punct = TRUE, remove_numbers = TRUE,
                                                    remove_symbols = TRUE, remove_url = TRUE))
  n <- quanteda::ntoken(toks)
  m400 <- rep(NA_real_, length(files)); m100 <- m400; mtld <- m400
  ok400 <- n >= 400; ok100 <- n >= 100
  if (any(ok400)) m400[ok400] <- quanteda.textstats::textstat_lexdiv(toks[ok400], measure = "MATTR",
                                                                     MATTR_window = 400)$MATTR
  if (any(ok100)) m100[ok100] <- quanteda.textstats::textstat_lexdiv(toks[ok100], measure = "MATTR",
                                                                     MATTR_window = 100)$MATTR
  for (i in which(n >= 50 & !(fo %in% no_mtld))) {
    k <- suppressMessages(koRpus::tokenize(paste(as.character(toks[[i]]), collapse = " "), format = "obj",
                                           lang = "en"))
    mtld[i] <- suppressMessages(koRpus::MTLD(k, quiet = TRUE))@MTLD$MTLD
  }
  rows[[fo]] <- data.frame(folder = fo, Filename = sub("\\.txt$", "", basename(files)), words = n,
                           MATTR400 = 100 * m400, MATTR100 = 100 * m100, MTLD = mtld)
  cat(fo, length(files), "texts\n")
}
out <- do.call(rbind, rows)
write.csv(out, "key feature results/lexical_diversity_R.csv", row.names = FALSE, fileEncoding = "UTF-8")
cat("quanteda.textstats", as.character(packageVersion("quanteda.textstats")), "| koRpus",
    as.character(packageVersion("koRpus")), "|", nrow(out), "texts\n")
