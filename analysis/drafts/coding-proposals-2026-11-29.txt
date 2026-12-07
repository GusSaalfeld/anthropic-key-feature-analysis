PROPOSALS - NOT PART OF THE MAIN ANALYSIS
Nothing in this folder changes the main pipeline, its results or the documentation outside this folder. Each
item waits for the analyst's approval before anything is merged.

1. Communication verbs by function (2026-11-29)
   comm_verb_sample.py -> comm_verb_sample.txt: a random sample (seed 2022) of 50 communication verbs from
   Anthropic and 50 from the press releases, in context.
   communication verbs coded sample.csv: the same 100 instances coded by function (codes A-H, defined in the
   'function' column; blank 'your code' column for checking). Coded by Claude, one coder: check or recode.
   Result: press releases 78% reporting others' words or research [95% CI 65-87%]; Anthropic 4% [1-13%].
   Anthropic: 44% involve a model (22% the model's own words, 16% prompting a model, 6% writing code), 24% the
   authors' own voice (reporting, signposting such as "described below", advising the reader).

2. MFTE word lists (Multi-Feature Tagger of English, Python 1.6.0.2; Le Foll & Shakir 2025; GPL-3.0)
   mfte/mfte-1.6.0.2-py3-none-any.whl: a copy of the package, kept for reading its word lists (MFTE itself was
   later installed in WSL and run on all corpora: item 5).
   mfte_lists_test.py -> mfte_lists_test.txt: the chapter's three approximated features counted with MFTE's
   word lists (from Biber 2006) instead of ours, on the same Stanford-tagged files.
   Communication verbs replicate better with MFTE's list (+0.82 against the chapter's +0.76; ours +1.08).
   Place nouns replicate poorly with either; time adjectives about equally well.

3. Genre-move traces (for the analyst's genre analysis)
   genre_checks.py -> genre_checks.txt: words per paragraph and per sentence, in-text citations, and in-text
   links in the Anthropic articles (links read from the read-only reference html, after the same removals
   as to_txt.py plus nav/header/footer and topic-tag links).
   Limits: paragraphs are lines of 8+ words ending in punctuation, so bullet points count as paragraphs;
   MICUSP files keep no paragraph breaks; footnote markers and reference lists were removed at extraction,
   so citations moved into footnotes are not counted in any corpus.

4. All hyperlinked phrases, coded by function (2026-11-29) - folder links/
   extract_links.py -> links_all.csv: every hyperlinked word or phrase in the running text of the 110 articles
   (footnote markers and bare URLs excluded; links inside nested blocks counted once), with its sentence.
   codebook.txt: codes S (supports a claim), X (simplifies: explains a term or named thing), D (detail of this
   work), P (promotes/navigates), O (other), B (site banner, excluded); rules added during coding are dated.
   codes_claude.txt / links_coded_by_claude.csv: Claude's code for all 1,805 links (one coder).
   summarise_links.py -> links_summary.txt: shares overall, by team and by destination.
   links_coding_sheet.csv: a BLIND random 100 (banners excluded, seed 2022) for the analyst to code.
   compare_codes.py: once the sheet is filled in, agreement with Claude (percentage, Cohen's kappa, disagreements).
   Note: links_summary.txt supersedes the link figures in genre_checks.txt (that count included the 108 site
   banners and counted links in nested blocks twice: 6.3 per 1,000 words there, 4.5 here).
   Second pass (2026-11-29): every link reread with the final rules (grouped by first-pass code, reread.txt).
   64 codes changed (3.5% of 1,805; pass2_changes.txt lists each with its reason); first-pass codes kept in
   codes_claude_pass1.txt. Net effect: S 42% -> 43%, X 30% -> 28%, D 15% -> 15%, P 11%, O 3% -> 2%.

5. MFTE run on all six corpora (2026-11-29) - folder mfte/
   MFTE 1.6.0.2 (Stanza tokenize+pos, extended tagset) in WSL ~/mfte-env; versions in mfte/environment.txt.
   How it was run (WSL has 3.7 GB; MFTE's Stanza step holds every 10-file chunk in memory):
     setup_and_pilot.sh   install + 5-text pilot.        run_all.sh   whole files (DeepMind finished this way).
     run_split.sh         long texts split at paragraph breaks into parts of at most ~2,500 words, tagged, and
                          the parts' raw counts summed back per text (split_and_aggregate.py; exact for
                          per-word rates; tested: it reproduces MFTE's own DeepMind table, max difference 0.0).
     run_batches.sh       press releases (2,943 files) in 20 batches of 150, one fresh MFTE process per batch,
                          merged with split_and_aggregate.py merge (union of columns; tested the same way).
     tag_one_by_one.py    MFTE's own one-file-at-a-time fallback, used for 2 batches whose chunks ran out of
                          memory (files 924315 and 969541 contain a 630- and a 362-word "sentence"; Stanza pads
                          a chunk to its longest sentence). Same function and settings as MFTE's batched step.
   output/<corpus>/Statistics: MFTE's tables, one row per text (Anthropic 110, 2024-25 55, DeepMind 48,
   papers 20, MICUSP 153, SPR 2,943). output/<corpus>/MFTE_Tagged: the tagged files.
   mfte_key_features.py -> mfte_report.txt (sections A-E) + mfte_all_features.csv: the main analysis's method
   (chapter's d, per 1,000 words, bootstrap CIs clustered by team, Cliff's delta) on MFTE's features.
   Definitions checked against the main analysis:
     MFTE NN is ALL nouns (proper nouns carry NN + NNP), so it is compared with nn_all_st; common nouns = NN - NNP.
     MFTE NOMZ is only added to nouns without another tag, so 47-58% of -tion/-ment/-ness/-ity nouns go to its
     noun classes instead (and the share differs by corpus); the report counts all of them (NOMZall) instead.
     MFTE's "other" tags (RBother, JJATother ...) are residuals of a class; flagged as overlaps in section D.
   Results in brief:
     A  46 shared features: r = 0.97 / 0.97 / 0.95 with the main analysis; same key verdict 44/46 (SPR vs
        students), 38/46 (Anthropic vs SPR), 37/46 (Anthropic vs students); most splits sit at the 0.5 cut-off.
     B  The chapter's features: r = 0.94 with the chapter, 12 of 17 key - the same failures as the main analysis
        (common nouns +0.06, present tense -0.13), so these are not a Stanford-tagger artefact.
     D  18 features MAT lacks; robust against both corpora: activity verbs (+1.27* / +1.33*) and quantifiers
        (+1.20* / +0.84*, mostly distributive each/every; also above DeepMind, +1.37*). Robust against SPR only:
        lexical density -1.00*, imperatives +0.99* (mixed: cross-references "see Appendix", prompts quoted,
        advice, some headings - needs hand coding), aspectual verbs +0.86*, relational adjectives +0.85*.
        Against students only: progressive aspect +0.79*.
     E  Draft-theme features: same verdict in 57 of 70 comparisons (52 of 64 since the main analysis takes
        communication verbs, place nouns and time adjectives from MFTE, so those are no longer a cross-check). Changes: emphatics fall below 0.5 (theme 2);
        attributive adjectives become key against students (theme 3, stronger); present tense +0.55 -> +0.50 and
        concessives -0.55 -> -0.46 (cut-off); ungrouped: common nouns, place nouns (vs SPR), place and time
        adverbials (vs students), hedges and "because" depend on the tagger.
   Follow-up checks (2026-11-29; scratch computations, figures here):
     Emphatics: in MAT, "more" and "most" are 82% of Anthropic's emphatics (Biber 1988 counts them); without
       them d = +0.15 (vs SPR) / +0.33 (vs students), not key. MFTE splits "more" between EMPH and QUAN and
       does not count "just", hence +0.48 / +0.46.
     Activity verbs track verb density: all classified lexical verbs +0.97 / +1.48, finite verbs +1.06 / +1.29;
       activity verbs' share of verbs +0.74 vs SPR (press releases favour verbs of saying), +0.42 vs students,
       -0.16 vs papers (same mix as the research papers).
     Quantifiers: each/every +1.38 / +0.97 (per 1,000: Anthropic 3.31, papers 4.40, MICUSP 1.41, SPR 0.79;
       article vs papers -0.42); other quantifiers +0.78 / +0.46, also above DeepMind (+1.21) and papers (+1.05).
   Approved change outside this folder: comparison/README.txt, replication check - the common-noun (and
   present-tense) failure is no longer called "a tagger difference"; the second tagger reproduces both.

6. Imperatives coded by function (2026-11-29) - folder imperatives/
   imperative_sample.py: random 100 of the 576 tokens MFTE tagged VIMP in the articles (seed 2022: the first 50,
   then 50 more from the rest with the same generator, so ids 1-50 are unchanged), each with its original line and
   the line before it -> imperatives_sample.csv, imperatives_coding_sheet.csv (BLIND, 100 rows).
   codebook.txt: T textual / P physical / C cognitive act (Hyland 2002), Q quoted, X not an imperative.
   codes_claude.txt -> summarise_imperatives.py -> imperatives_summary.txt: 62% address the reader [52-71%]
   (T 24%, P 19% - mostly three how-to articles, C 19%), Q 13%, X 25% (often figure captions). At the lower bound,
   Anthropic's directives to the reader are 3.7x the press releases' imperative rate and 1.5x the students'.
   (After the first 50: 70% [56-81%].) compare_imperatives.py: agreement and kappa once the sheet is filled in.

APPROVED 2026-11-29: the MFTE analysis (items 2 and 5) and the imperatives coding (item 6) are part of the study
as a second tagger and supplementary features; the draft themes cite them.
DECIDED 2026-11-29: MAT stays the main tagger (Biber 1988 features and dimensions); the three word lists built for
this study (communication verbs, place nouns, time adjectives) are replaced by MFTE's Biber 2006 classes in the
main analysis (mfte_tags.py, key_features.py). The MFTE output in mfte/output/ is therefore part of the main
pipeline, although it stays in this folder.
