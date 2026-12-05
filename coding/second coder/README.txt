Second coding: blind sheets only
================================
This folder holds only what a second coder should see: five blind coding sheets and their codebooks. Claude's
codes and the sheets' sources (corpus, article) are kept elsewhere; do not open the other coding folders while
coding.

  Sheet                                   Rows  Codebook                           Code column
  will_we_coding_sheet.csv                 300  will_we_codebook.txt               code
  imperatives_coding_sheet.csv             100  imperatives_codebook.txt           your code (T/P/C/Q/X)
  links_coding_sheet.csv                   100  links_codebook.txt                 your code (S/X/D/P/O)
  communication verbs coding sheet.csv     100  communication verbs codebook.txt   code
  tagger_accuracy_sheet.csv                967  the question on each row          your code (Y/N, empty if unsure)

How:
- Code each line from its codebook, one code per line.
- Rows are in random order. Leave a row empty if you can't decide.
- tagger_accuracy_sheet.csv (added 2026-12-02) checks the taggers, not Claude: each row asks whether the marked word
  is the feature named; answer from the line alone. Then run  Rscript "coding/tagger accuracy/tagger_accuracy.R".
- Then run, from the corpus root:  Rscript "coding/second coder/second_coder_agreement.R"
  It prints agreement, Cohen's kappa and Krippendorff's alpha with Claude's codes (irr package), per sheet, and
  lists the disagreements. Results are written to second_coder_agreement.txt. (It replaced compare_second_coder.py
  on 2026-12-02; add --test to see it work before you have coded.)

Disclosure for the paper:
- Claude (Anthropic's model) made all first codes.
- The planned second coder is the author, who also drafted the themes these codes test.
- A third coder on a subset (e.g. 50 lines per sheet) would strengthen this (review of 2026-11-30, point 8b).
