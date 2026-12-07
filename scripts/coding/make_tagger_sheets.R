# Hand-check of the taggers' accuracy on these texts (2026-12-02; methodological critique, point 5).
# Agreement between MAT and MFTE shows consistency, not accuracy; web articles (headings, lists, code, model names) are
# not the prose the taggers were built for. For seven claim-bearing features this draws, from the Anthropic articles
# and from the press releases (the main reference):
#   precision sample  50 instances the tagger tagged as the feature        -> how many really are the feature?
#   recall sample     25 candidates of the same kind it did NOT tag         -> how many are missed instances?
#     (candidates: the feature's word forms left untagged, or for open classes a defined set of near-misses; see CAND)
# The two samples are mixed in random order in one blind sheet per feature, so the coder does not know which tokens the
# tagger tagged. The key (corpus, text, sample type) and the counts needed to estimate recall are kept here, outside the
# coding sheet (analysis/4-coding/tagger-accuracy/). Analysis: tagger_accuracy.R.
# Sources: MAT's tagged files (corpus/anthropic-2025-26/txt/<team>/MAT_*/<text>_MAT.txt; corpus/press-releases/sample/MAT_eurekalert/) and, for
# imperatives, which MAT does not tag, MFTE's (corpus/tagger-output/mfte/<corpus>/MFTE_Tagged/).
# Run once from the project root: Rscript scripts/coding/make_tagger_sheets.R (seed fixed; it refuses to overwrite).

set.seed(20261202)
OUTK <- OUTS <- "analysis/4-coding/tagger-accuracy"
N_PREC <- 50; N_REC <- 25; WIN <- 12
if (file.exists(file.path(OUTK, "key.csv"))) stop("sheets already drawn: key.csv exists (delete it on purpose to redraw)")

read_mat_tagged <- function(files) {      # one row per token: text, position, word, main tag, extra tags
  do.call(rbind, lapply(files, function(f) {
    l <- readLines(f, encoding = "UTF-8", warn = FALSE); l <- l[nzchar(trimws(l))]
    first <- sub(" .*$", "", l); extra <- ifelse(grepl(" ", l, fixed = TRUE), sub("^[^ ]* ", "", l), "")
    data.frame(text = sub("(_MAT)?(__part\\d+)?\\.txt$", "", basename(f)), pos = seq_along(l),
               word = sub("_[^_]*$", "", first), tag = sub("^.*_", "", first), extra = extra)
  }))
}
SRC <- list(
  MAT = list(Anthropic = Sys.glob("corpus/anthropic-2025-26/txt/*/MAT_*/*_MAT.txt"), SPR = Sys.glob("corpus/press-releases/sample/MAT_eurekalert/*_MAT.txt")),
  MFTE = list(Anthropic = Sys.glob("corpus/tagger-output/mfte/anthropic/MFTE_Tagged/*.txt"),
              SPR = Sys.glob("corpus/tagger-output/mfte/spr/MFTE_Tagged/*.txt")))
TEAMS <- c("alignment", "economics", "frontier red team", "interpretability", "societal impacts", "science", "engineering")
SRC$MAT$Anthropic <- SRC$MAT$Anthropic[vapply(strsplit(SRC$MAT$Anthropic, "/"), `[`, "", 2) %in% TEAMS]
for (k in names(SRC)) for (c in names(SRC[[k]])) if (!length(SRC[[k]][[c]])) stop("no tagged files: ", k, " ", c)

has <- function(t, x) grepl(paste0("(^| )\\Q", x, "\\E( |$)"), t$extra, perl = TRUE)
w <- function(t) tolower(t$word)
# feature: question for the coder, tagger, tagged instances, recall candidates (untagged)
FEAT <- list(
  list("pronoun it", "Is the marked word the pronoun 'it' (not part of a name, code or a quoted string)?", "MAT",
       function(t) t$tag == "PIT", function(t) w(t) == "it" & t$tag != "PIT"),
  list("pro-verb do", "Is the marked 'do' a pro-verb, standing in for a verb or clause mentioned elsewhere (as in 'we did')?", "MAT",
       function(t) has(t, "[PROD]"), function(t) w(t) %in% c("do", "does", "did", "done", "doing") & !has(t, "[PROD]")),
  list("contractions", "Is the marked form a contraction (such as 're, 'll, n't, 's for is/has)?", "MAT",
       function(t) has(t, "[CONT]"), function(t) grepl("^'|^n't$", w(t)) & !has(t, "[CONT]")),
  list("attributive adjectives", "Is the marked word an adjective placed before a noun it describes?", "MAT",
       function(t) t$tag == "JJ",
       function(t) { nxt <- c(t$tag[-1], ""); t$tag != "JJ" & nxt == "NN" & grepl("(al|ous|ive|ful|ic|able|ible|ary|ent|ant|less)$", w(t)) & nchar(w(t)) > 4 }),
  list("phrasal coordination", "Does the marked 'and'/'or' join two words or phrases of the same kind (not two clauses)?", "MAT",
       function(t) t$tag == "PHC", function(t) w(t) %in% c("and", "or") & t$tag != "PHC"),
  list("prediction modals", "Is the marked word a modal of prediction or volition (will, would, shall, 'll, 'd)?", "MAT",
       function(t) t$tag == "PRMD", function(t) w(t) %in% c("will", "would", "shall", "'ll", "'d", "wo") & t$tag != "PRMD"),
  list("imperatives", "Is the marked verb an imperative (a command or instruction, as in 'See the appendix')?", "MFTE",
       function(t) t$tag == "VIMP" | has(t, "VIMP"),
       function(t) { prev <- c(".", t$tag[-nrow(t)]); prev[c(TRUE, t$text[-1] != t$text[-nrow(t)])] <- "."
                     t$tag %in% c("VB", "VPRT") & prev %in% c(".", ":", "-LRB-", "``") & !(t$tag == "VIMP" | has(t, "VIMP")) }))

tok <- lapply(SRC, function(s) lapply(s, read_mat_tagged))
context <- function(t, i) {               # the marked token with WIN tokens either side, from the same text
  same <- which(t$text == t$text[i]); lo <- max(min(same), i - WIN); hi <- min(max(same), i + WIN)
  ws <- t$word[lo:hi]; ws[i - lo + 1] <- paste0("[[", ws[i - lo + 1], "]]"); paste(ws, collapse = " ")
}
key <- list(); counts <- list(); sheets <- list()
for (F in FEAT) for (corp in c("Anthropic", "SPR")) {
  t <- tok[[F[[3]]]][[corp]]; tg <- which(F[[4]](t)); cd <- which(F[[5]](t))
  counts[[length(counts) + 1]] <- data.frame(feature = F[[1]], corpus = corp, tagger = F[[3]], tagged = length(tg), candidates = length(cd))
  pick <- function(v, n) if (length(v) <= n) v else sample(v, n)
  for (kind in c("tagged", "candidate")) { idx <- pick(if (kind == "tagged") tg else cd, if (kind == "tagged") N_PREC else N_REC)
    if (!length(idx)) next
    key[[length(key) + 1]] <- data.frame(feature = F[[1]], corpus = corp, sample = kind, text = t$text[idx], token = t$word[idx],
                                         line = vapply(idx, function(i) context(t, i), "")) }
}
K <- do.call(rbind, key); K <- K[sample(nrow(K)), ]; K$id <- seq_len(nrow(K))
write.csv(K[c("id", "feature", "corpus", "sample", "text", "token", "line")], file.path(OUTK, "key.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(do.call(rbind, counts), file.path(OUTK, "counts.csv"), row.names = FALSE, fileEncoding = "UTF-8")
Q <- vapply(FEAT, `[[`, "", 2); names(Q) <- vapply(FEAT, `[[`, "", 1)
S <- data.frame(id = K$id, feature = K$feature, question = Q[K$feature], line = K$line, `your code (Y/N, empty if unsure)` = "", check.names = FALSE)
S <- S[order(S$feature, S$id), ]
write.csv(S, file.path(OUTS, "tagger_accuracy_sheet.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat(nrow(S), "rows in", file.path(OUTS, "tagger_accuracy_sheet.csv"), "\n"); print(do.call(rbind, counts))
