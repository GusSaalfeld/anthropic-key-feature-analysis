# Intervals for the coded samples with the survey package (Lumley), replacing this study's own bootstrap and
# Wilson code (2026-12-02). One method for every sample: a design-based proportion with its 95% interval by
# svyciprop(method = "beta") (Korn & Graubard), with the ARTICLE as the cluster wherever the sample records it,
# because tokens from one article are not independent.
#   will/we        coding/will_we (sample + the final codes, codes_final.txt): clustered by article
#   imperatives    coding/imperatives/imperatives_sample.csv: clustered by article
#   comm. verbs    coding/communication verbs coded sample.csv: no article recorded, so tokens are independent
#                  (equivalent to an exact binomial interval)
#   links          all 1,805 links were coded (a census), so they need no interval
# A share of 0% or 100% gets the exact binomial (Clopper-Pearson) interval, since the beta method gives none there.
# The ratio of stance uses (Anthropic / press releases, per 1,000 words) uses the delta method on the log scale,
# with MAT's prediction-modal rates treated as fixed (as before). MAT's average rows are excluded from those rates
# (summarise_will_we.py included them).
# will/we (2026-12-05): the final codes under will codebook 2.2 and we codebook 2.4 - agreed by both coders,
# reconciled, or Claude's alone where only Claude coded (codes_final.txt, made by make_final_codes.py; each code's
# source is recorded). Imperatives and communication verbs: Claude's version 1 codes.
# Output: key feature results/coding_intervals_R.txt.  Run from the corpus root: Rscript analysis/coding_intervals.R

suppressMessages(library(survey))
P <- "analysis/4-coding"
out <- c(sprintf("Coded shares with 95%% intervals (survey %s, svyciprop method \"beta\"; R %s.%s). will/we: final codes (agreed, reconciled or Claude only); imperatives, communication verbs: Claude's codes.",
                 packageVersion("survey"), R.version$major, R.version$minor), "")
say <- function(...) out <<- c(out, sprintf(...))

share <- function(df, set, cluster = NULL) {
  df$y <- as.numeric(df$code %in% set); df$w <- 1                  # every token counts equally
  des <- if (is.null(cluster)) svydesign(ids = ~1, weights = ~w, data = df) else
    svydesign(ids = reformulate(cluster), weights = ~w, data = df)
  k <- sum(df$y); n <- nrow(df)
  if (k == 0 || k == n) {                    # the beta method has no interval at 0% or 100%: exact binomial
    ci <- binom.test(k, n)$conf.int; return(c(k = k, n = n, p = k / n, lo = ci[1], hi = ci[2], se = 0))
  }
  ci <- svyciprop(~y, des, method = "beta")
  c(k = k, n = n, p = unname(coef(ci)), lo = unname(attr(ci, "ci")[1]),
    hi = unname(attr(ci, "ci")[2]), se = unname(SE(svymean(~y, des))))
}
line <- function(lab, s) say("  %-46s %3d/%-3d %3.0f%% [%2.0f-%2.0f%%]", lab, s["k"], s["n"], 100 * s["p"],
                             100 * s["lo"], 100 * s["hi"])

# --- will / we ---------------------------------------------------------------------------------------------
S <- read.csv(file.path(P, "will-we", "will_we_sample.csv"), fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE)
cl <- readLines(file.path(P, "will-we", "codes_final.txt"), encoding = "UTF-8")
cl <- do.call(rbind, lapply(strsplit(trimws(cl[grepl("^[0-9]", cl)]), "[ \t]+"), `[`, 1:2))   # id, code (then the source)
S$code <- cl[match(S$id, as.integer(cl[, 1])), 2]
stopifnot(!anyNA(S$code))
NAMES <- c(S = "stance (forecast, plan, supposition)", D = "description", R = "reported/quoted", X = "not this feature",
           F = "first-hand (authors, team, organisation)", N = "inclusive/generic", Q = "quoted")
rate <- function(glob, drop) {
  st <- do.call(rbind, lapply(Sys.glob(glob), read.csv, check.names = FALSE))
  st <- st[!st$Filename %in% drop, ]                      # MAT's average row per folder
  1000 * sum(st$PRMD / 100 * st$Tokens) / sum(st$Tokens)
}
teams <- c("alignment", "economics", "frontier red team", "interpretability", "societal impacts", "science", "engineering")
R <- c(Anthropic = rate("corpus/anthropic-2025-26/txt/*/MAT_*/Statistics/Statistics_*.csv", teams),
       SPR = rate("corpus/press-releases/sample/MAT_*/Statistics/Statistics_*.csv", "eurekalert"))
stance <- list()
say("1. WILL / WE (clustered by article)")
for (f in c("will", "we")) for (corp in c("Anthropic", "SPR")) {
  g <- S[S$feature == f & S$corpus == corp, ]
  say("%s - %s: %d tokens from %d texts (at most %d from one)", toupper(f), corp, nrow(g), length(unique(g$article)),
      max(table(g$article)))
  for (c in names(sort(table(g$code), decreasing = TRUE))) line(sprintf("%s %s", c, NAMES[c]), share(g, c, "article"))
  if (f == "will") {
    s <- share(g, "S", "article"); stance[[corp]] <- s
    line("writer's stance (S)", s)
    say("    ~ %.2f stance uses per 1,000 words (prediction modals %.2f per 1,000)", R[corp] * s["p"], R[corp])
  } else {
    line("own voice (F)", share(g, "F", "article")); line("quoted (Q)", share(g, "Q", "article"))
  }
}
a <- stance$Anthropic; s <- stance$SPR
lr <- log((R["Anthropic"] * a["p"]) / (R["SPR"] * s["p"]))
se <- sqrt((a["se"] / a["p"])^2 + (s["se"] / s["p"])^2)
say("Stance uses per 1,000 words, Anthropic / press releases: %.1fx [%.1f-%.1fx] (delta method; rates fixed)",
    exp(lr), exp(lr - 1.96 * se), exp(lr + 1.96 * se))

# --- imperatives -------------------------------------------------------------------------------------------
I <- read.csv(file.path(P, "imperatives", "imperatives_sample.csv"), fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE,
              check.names = FALSE)
I$code <- I[["Claude code"]]
INAMES <- c(T = "textual act", P = "physical act (advice)", C = "cognitive act", Q = "quoted", X = "not an imperative")
say(""); say("2. IMPERATIVES, Anthropic (clustered by article; %d tokens from %d articles)", nrow(I), length(unique(I$article)))
for (c in names(INAMES)) line(sprintf("%s %s", c, INAMES[c]), share(I, c, "article"))
line("addressed to the reader (T+P+C)", share(I, c("T", "P", "C"), "article"))

# --- communication verbs -----------------------------------------------------------------------------------
V <- read.csv(file.path(P, "communication-verbs", "coded-sample.csv"), fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE)
say(""); say("3. COMMUNICATION VERBS (no article recorded: tokens treated as independent)")
for (corp in c("Anthropic", "SPR")) {
  g <- V[V$corpus == corp, ]
  line(sprintf("%s: A reporting others' words or research", corp), share(g, "A"))
  line(sprintf("%s: B authors' own voice", corp), share(g, "B"))
  line(sprintf("%s: C+D talking with or about a model", corp), share(g, c("C", "D")))
}
say(""); say("4. LINKS: all 1,805 were coded (a census): shares in coding/links/links_summary.txt need no interval.")
writeLines(out, "analysis/4-coding/coding_intervals_R.txt"); cat(out, sep = "\n")
