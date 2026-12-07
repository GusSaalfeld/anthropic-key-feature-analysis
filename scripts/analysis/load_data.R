# Reads the taggers' output into the per-text tables every analysis script uses (2026-12-02). No statistics here.
# Replaces the loading code of key_features.py, mfte_tags.py, export_per_text.py and mfte_key_features.py (archived
# in frozen/), with the same definitions.
#
# Inputs (made outside the pipeline, REPRODUCING.md):
#   MAT 1.3.3 (Tag and Analyse)  <folder>/MAT_*/Statistics/{Statistics,Dimensions}_*.csv and <folder>/ST_*/ST_*.txt
#   MFTE 1.6.0.2                 MFTE results/output/<corpus>/Statistics/*.csv and MFTE_Tagged/*.txt
#   lexical_diversity.R          key feature results/lexical_diversity_R.csv
#   team of each 2024-25 article corpus 2024-25/reference html/manifest.csv
# Outputs (key feature results/):
#   per_text_features.csv    one row per text: MAT's rates (per 100 tokens), three counts from MAT's tagged text
#                            (proper, common and all nouns; "the"; per 1,000 words, punctuation excluded), MFTE's
#                            communication verbs, place nouns and time adjectives (Biber 2006 lists; per 1,000 words),
#                            lexical diversity computed from the texts (a check, not tagger output), and the chapter's
#                            two combined features. MAT's TTR (types in the first 400 tokens) is left empty for texts
#                            under 400 tokens, which get a lower count from their length alone (validation T4).
#   per_text_dimensions.csv  MAT's Biber (1988) dimension scores, closest text type and token count
#   per_text_zscores.csv     MAT's z-scores (Biber's 1988 norms), from which MAT sums the dimensions
#   per_text_mfte.csv        every MFTE feature (per 1,000 words, except AWL, TTR, LDE), with the combined measures
#                            the themes use and counts taken from MFTE's tagged text
# Corpora: Anthropic (7 teams), SPR, MICUSP, Papers, DeepMind, OpenAI, Anthropic 2024-25, the three AI-lab corpora
# extracted with Trafilatura (check D) and, MFTE only, the re-prepared texts of check A.
# Run: Rscript analysis/load_data.R

source("scripts/analysis/common.R")
PUNCT <- c(",", ".", ":", "``", "''", "-LRB-", "-RRB-", "$", "#", "SYM", "LS", "POS")
SUFFIX <- "^[A-Za-z-]{5,}(tions?|ments?|ness|nesses|ity|ities)$"          # Biber's (1988) nominalisation rule

# ---- MAT ------------------------------------------------------------------------------------------------------
read_mat <- function(path, kind) {                 # one MAT table without its corpus-average row
  x <- read.csv(path, check.names = FALSE, colClasses = "character", fileEncoding = "UTF-8-BOM")
  x <- x[, names(x) != "" & !is.na(names(x)), drop = FALSE]
  x <- x[x$Filename != "" & x$Filename != sub(paste0("^", kind, "_(.*)\\.csv$"), "\\1", basename(path)), ]
  for (k in setdiff(names(x), c("Filename", "Closest Text Type"))) x[[k]] <- suppressWarnings(as.numeric(x[[k]]))
  x
}
st_features <- function(folder) {                  # counts from MAT's Stanford-tagged files, per 1,000 words
  st <- Sys.glob(file.path(folder, "ST_*"))
  if (!length(st)) stop("no ST_ folder in ", folder)
  files <- sort(Sys.glob(file.path(st[1], "ST_*.txt")), method = "radix")
  rows <- lapply(files, function(f) {
    s <- iconv(readLines(f, encoding = "UTF-8", warn = FALSE), "UTF-8", "UTF-8", sub = "�")
    tok <- unlist(strsplit(s, "\\s+", perl = TRUE)); tok <- tok[grepl("_", tok, fixed = TRUE)]
    w <- sub("_[^_]*$", "", tok); tag <- sub("^.*_", "", tok)
    keep <- !(tag %in% PUNCT) & grepl("[\\p{L}\\p{N}]", w, perl = TRUE)
    w <- tolower(w[keep]); tag <- tag[keep]
    c(nn_proper = sum(tag %in% c("NNP", "NNPS")), nn_common = sum(tag %in% c("NN", "NNS")), all_def_art = sum(w == "the"),
      words = max(length(w), 1))
  })
  m <- do.call(rbind, rows); words <- m[, "words"]
  out <- data.frame(Filename = substring(basename(files), 4, nchar(basename(files)) - 4))
  out[c("nn_proper", "nn_common", "all_def_art")] <- 1000 * m[, c("nn_proper", "nn_common", "all_def_art")] / words
  out$nn_all_st <- 1000 * (m[, "nn_proper"] + m[, "nn_common"]) / words
  out
}

# ---- MFTE -----------------------------------------------------------------------------------------------------
mfte_tagged <- function(name) {                    # counts from MFTE's tagged files, parts of a text summed
  files <- sort(Sys.glob(file.path(MFTE_OUT, name, "MFTE_Tagged", "*.txt")), method = "radix")
  stem <- sub("(__part\\d+)?\\.txt$", "", basename(files), perl = TRUE)
  per <- lapply(files, function(f) {
    s <- readLines(f, encoding = "UTF-8", warn = FALSE)
    first <- sub(" .*$", "", s); rest <- ifelse(grepl(" ", s, fixed = TRUE), sub("^[^ ]* ", "", s), "")
    ok <- grepl("_", first, fixed = TRUE); first <- first[ok]; rest <- rest[ok]
    w <- sub("_[^_]*$", "", first); tag <- sub("^.*_", "", first)
    extra <- function(t) grepl(paste0("(^| )", t, "( |$)"), rest)
    suffix <- grepl(SUFFIX, w, perl = TRUE, ignore.case = TRUE)
    c(NOMZall = sum(tag == "NN" & suffix),                     # MFTE's own NOMZ misses nouns in its noun classes
      NOMZ_any = sum((tag == "NN" | extra("NN")) & suffix),    # the same with NN as any of the token's tags
      QUANeach = sum((tag == "QUAN" | extra("QUAN")) & tolower(w) %in% c("each", "every")),
      the = sum(tolower(w) == "the"))
  })
  m <- rowsum(do.call(rbind, per), stem)
  data.frame(Filename = rownames(m), m, check.names = FALSE)
}
mfte_load <- function(name) {
  f <- file.path(MFTE_OUT, name, "Statistics", "counts_word-based_normed.csv")
  if (!file.exists(f)) stop("no MFTE output for ", name)
  x <- read.csv(f, check.names = FALSE, colClasses = c(Filename = "character"))
  x$Filename <- sub("\\.txt$", "", x$Filename)
  rate <- setdiff(names(x), c("Filename", "Words", "AWL", "TTR", "LDE"))
  x[rate] <- x[rate] * 10                          # MFTE: per 100 words -> per 1,000 words, as in the chapter
  raw <- read.csv(file.path(MFTE_OUT, name, "Statistics", "counts_raw.csv"), check.names = FALSE,
                  colClasses = c(Filename = "character"))
  nw <- setNames(raw$Words, sub("\\.txt$", "", raw$Filename))[x$Filename]
  # every text needs its raw word count (the same as the normed table's) and its tagged file, and must have words
  if (any(is.na(nw)) || any(nw != x$Words)) stop(name, ": counts_raw.csv and counts_word-based_normed.csv disagree on texts or words")
  if (any(x$Words <= 0)) stop(name, ": texts without words: ", paste(x$Filename[x$Words <= 0], collapse = ", "))
  tc <- mfte_tagged(name); miss <- setdiff(x$Filename, tc$Filename)
  if (length(miss)) stop(name, ": no MFTE_Tagged file for ", paste(head(miss, 5), collapse = ", "))
  tc <- tc[match(x$Filename, tc$Filename), ]
  for (k in c("NOMZall", "QUANeach", "the", "NOMZ_any")) x[[k]] <- 1000 * tc[[k]] / x$Words   # per 1,000 words
  # NOMZ_any: MFTE's nominalisations for MAT's NOMZ (dimensions_two_taggers.R)
  x
}

# ---- corpora --------------------------------------------------------------------------------------------------
lexdiv <- read.csv(res("lexical_diversity_R.csv"), check.names = FALSE, colClasses = c(Filename = "character"))
man <- read.csv(file.path(EARLIER, "reference-html", "manifest.csv"), fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE)
team_2024 <- setNames(tolower(man$team), sub("\\.html$", "", man$file))

# One row per corpus: its text folder(s), its MFTE output, and the corpus whose texts it must contain (the re-prepared
# and Trafilatura versions hold the same texts as their originals). MAT was run on all but the re-prepared texts.
CORP <- data.frame(
  corpus = c(CORPORA, "Anthropic (re-prepared)", "SPR (re-prepared)",
             "Anthropic (Trafilatura)", "DeepMind (Trafilatura)", "OpenAI (Trafilatura)"),
  mfte = c("anthropic", "spr", "micusp", "papers", "deepmind", "openai", "anthropic_2024_25", "anthropic_body", "spr_body",
           "traf_anthropic", "traf_deepmind", "traf_openai"),
  base = c(CORPORA, "Anthropic", "SPR", "Anthropic", "DeepMind", "OpenAI"),
  mat = c(rep(TRUE, 7), FALSE, FALSE, rep(TRUE, 3)))
CORP$folders <- list(file.path(CORPUS[["anthropic"]], TEAMS), CORPUS[["spr"]], CORPUS[["micusp"]], CORPUS[["papers"]],
                     CORPUS[["deepmind"]], CORPUS[["openai"]], file.path(EARLIER, "txt"),
                     file.path(CORPUS[["body_only"]], "anthropic"), file.path(CORPUS[["body_only"]], "spr"),
                     file.path(CORPUS[["trafilatura"]], "anthropic"), file.path(CORPUS[["trafilatura"]], "deepmind"),
                     file.path(CORPUS[["trafilatura"]], "openai"))
if (length(CORP$folders) != nrow(CORP)) stop("CORP$folders needs one entry per corpus")
mfte_cache <- list()
mfte_get <- function(name) { if (is.null(mfte_cache[[name]])) mfte_cache[[name]] <<- mfte_load(name); mfte_cache[[name]] }

# ---- MAT per-text tables --------------------------------------------------------------------------------------
mat_folder <- function(corpus, folder, mfte) {             # one MAT folder: Statistics (+ extra counts), Dimensions, Zscores
  stat <- Sys.glob(file.path(folder, "MAT_*", "Statistics", "Statistics_*.csv"))
  if (length(stat) != 1) stop("expected one MAT Statistics file in ", folder)
  st <- read_mat(stat, "Statistics")
  dm <- read_mat(sub("Statistics_", "Dimensions_", stat), "Dimensions")
  zs <- read_mat(sub("Statistics_", "Zscores_", stat), "Zscores")
  # MAT's three tables, its tagged files and MFTE must cover exactly the same texts
  if (!setequal(st$Filename, dm$Filename) || !setequal(st$Filename, zs$Filename) || anyDuplicated(st$Filename))
    stop(folder, ": MAT's Statistics, Dimensions and Zscores files list different texts")
  stf <- st_features(folder)
  if (length(setdiff(st$Filename, stf$Filename))) stop(folder, ": texts without a MAT tagged (ST_) file")
  st <- merge(st, stf, by = "Filename", all.x = TRUE, sort = FALSE)
  mf <- mfte_get(mfte)
  if (length(setdiff(st$Filename, mf$Filename))) stop(folder, ": texts missing from MFTE's output ", mfte, ": ",
                                                     paste(head(setdiff(st$Filename, mf$Filename), 5), collapse = ", "))
  three <- data.frame(Filename = mf$Filename, vb_comm = mf$COMM, nn_place = mf$NNPLACE, jj_time = mf$JJTIME)
  st <- merge(st, three, by = "Filename", all.x = TRUE, sort = FALSE)
  st$TTR[st$Tokens < 400] <- NA
  lx <- lexdiv[lexdiv$folder == folder, c("Filename", "MATTR400", "MATTR100", "MTLD")]
  if (!nrow(lx) || !all(st$Filename %in% lx$Filename)) stop("lexical_diversity_R.csv lacks ", folder, ": run Rscript analysis/lexical_diversity.R")
  st <- merge(st, lx, by = "Filename", all.x = TRUE, sort = FALSE)
  st$`[PASS]+[BYPA]` <- st$`[PASS]` + st$`[BYPA]`
  st$`POMD+NEMD+PRMD` <- st$POMD + st$NEMD + st$PRMD
  dm$Tokens <- st$Tokens[match(dm$Filename, st$Filename)]
  lapply(list(P = st, D = dm, Z = zs), function(x) cbind(corpus = corpus, team = NA_character_, x))
}
parts <- list()
for (i in which(CORP$mat)) for (j in seq_along(CORP$folders[[i]])) {
  r <- mat_folder(CORP$corpus[i], CORP$folders[[i]][j], CORP$mfte[i])
  if (CORP$corpus[i] == "Anthropic") r <- lapply(r, function(x) { x$team <- TEAMS[j]; x })   # Anthropic: team = folder
  parts[[length(parts) + 1]] <- r
}
P <- do.call(rbind, lapply(parts, `[[`, "P")); D <- do.call(rbind, lapply(parts, `[[`, "D")); Z <- do.call(rbind, lapply(parts, `[[`, "Z"))

# texts and teams: a version of a corpus keeps only its original's texts (the same articles, extracted again) and
# their teams; the earlier year's teams come from its manifest
anth_team <- setNames(P$team[P$corpus == "Anthropic"], P$Filename[P$corpus == "Anthropic"])
fix_texts <- function(x) {
  for (k in which(CORP$base != CORP$corpus & CORP$corpus %in% x$corpus)) {
    cp <- CORP$corpus[k]; keep <- P$Filename[P$corpus == CORP$base[k]]
    x <- x[x$corpus != cp | x$Filename %in% keep, ]
    if (sum(x$corpus == cp) != length(keep)) stop(cp, ": ", sum(x$corpus == cp), " texts, expected ", length(keep))
  }
  r <- x$corpus %in% CORP$corpus[CORP$base == "Anthropic" & CORP$corpus != "Anthropic"]; x$team[r] <- unname(anth_team[x$Filename[r]])
  r <- x$corpus == "Anthropic 2024-25"; x$team[r] <- unname(team_2024[x$Filename[r]])
  if (anyNA(x$team[x$corpus %in% TEAMED])) stop("texts of a teamed corpus without a research team")
  x
}
P <- fix_texts(P); D <- fix_texts(D); Z <- fix_texts(Z)
measures <- setdiff(names(P), c("corpus", "team", "Filename", "Tokens"))
write_exact(P[, c("corpus", "team", "Filename", measures)], res("per_text_features.csv"))
write_exact(D[, c("corpus", "team", "Filename", "Tokens", paste0("Dimension", 1:6), "Closest Text Type")],
            res("per_text_dimensions.csv"))
write_exact(Z, res("per_text_zscores.csv"))

# ---- MFTE per-text table --------------------------------------------------------------------------------------
M <- lapply(seq_len(nrow(CORP)), function(i) {
  cp <- CORP$corpus[i]; x <- mfte_get(CORP$mfte[i])
  want <- P$Filename[P$corpus == CORP$base[i]]
  x <- x[x$Filename %in% want, ]
  if (nrow(x) != length(want)) stop(cp, ": MFTE has ", nrow(x), " of the ", length(want), " texts")
  lx <- lexdiv[lexdiv$folder %in% CORP$folders[[i]], ]
  if (!all(x$Filename %in% lx$Filename)) stop("lexical_diversity_R.csv lacks texts of ", cp, ": run Rscript analysis/lexical_diversity.R")
  x$MATTR400 <- lx$MATTR400[match(x$Filename, lx$Filename)]      # empty for texts under 400 words, as intended
  cbind(corpus = cp, team = NA_character_, x)
})
cols <- unique(unlist(lapply(M, names)))
M <- do.call(rbind, lapply(M, function(x) { for (k in setdiff(cols, names(x))) x[[k]] <- 0; x[cols] }))  # absent tag = never occurred
r <- M$corpus %in% CORP$corpus[CORP$base == "Anthropic"]; M$team[r] <- unname(anth_team[M$Filename[r]])
r <- M$corpus == "Anthropic 2024-25"; M$team[r] <- unname(team_2024[M$Filename[r]])
if (anyNA(M$team[M$corpus %in% TEAMED])) stop("MFTE texts of a teamed corpus without a research team")
MOD <- c("MDCA", "MDCO", "MDMM", "MDNE", "MDWO", "MDWS")
M$MD_all <- rowSums(M[MOD]); M$NNcommon <- M$NN - M$NNP; M$QUANother <- M$QUAN - M$QUANeach
M$VBfinite <- rowSums(M[c("VPRT", "VBD", "VIMP", MOD)])
M$VBclass <- rowSums(M[c("ACT", "COMM", "MENTAL", "CAUSE", "OCCUR", "EXIST", "ASPECT")])
M$ACTshare <- ifelse(M$VBclass == 0, NA, 100 * M$ACT / M$VBclass)    # % of classified verbs, not per 1,000 words
write_exact(M, res("per_text_mfte.csv"))

cat(sprintf("%d texts in per_text_features.csv (%d measures), %d in per_text_dimensions.csv, %d in per_text_mfte.csv\n",
            nrow(P), length(measures), nrow(D), nrow(M)))
print(table(P$corpus)); print(table(M$corpus))
