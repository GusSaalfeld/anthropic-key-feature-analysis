"""Where the study's files live (the repository layout of 2026-12-05), for the Python scripts. The R analysis has the
same list in scripts/analysis/paths.R. A script in scripts/<folder>/ imports it with:
    import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # the repository root


def p(*parts):
    return os.path.join(ROOT, *parts)


# ---- the corpora (the texts themselves are not shared; WITHHELD.md) ----
ANTHROPIC = p('corpus', 'anthropic-2025-26')
ANTHROPIC_TXT = os.path.join(ANTHROPIC, 'txt')              # txt/<team>/<article>.txt, and MAT's output per team
ANTHROPIC_HTML = os.path.join(ANTHROPIC, 'html')            # html/<team>/: the cleaned pages
REFERENCE_HTML = os.path.join(ANTHROPIC, 'reference-html')  # the unmodified pages (read-only) and manifest.csv
EARLIER = p('corpus', 'anthropic-2024-25')                  # the same layout: txt/, html/<team>/, reference-html/
PRESS = p('corpus', 'press-releases')                       # the sample lists (eurekalert_*.csv)
SPR = os.path.join(PRESS, 'sample')                         # the 2,943 press releases analysed
SPR_AI = os.path.join(PRESS, 'ai-topic')                    # 460 press releases about AI (topic check)
SPR_RAW = os.path.join(PRESS, 'uncleaned')                  # the sample before cleaning (check)
MICUSP = p('corpus', 'student-reports')
PAPERS = p('corpus', 'research-papers')                     # raw/, grobid/, txt/
DEEPMIND = p('corpus', 'peer-labs', 'deepmind')             # raw/, txt/
OPENAI = p('corpus', 'peer-labs', 'openai')
EXTRACTION = p('corpus', 'extraction-check')                # body-only/, trafilatura/
MFTE = p('corpus', 'tagger-output', 'mfte')                 # MFTE's output, one folder per corpus
DOWNLOADS = p('corpus', 'downloads')                        # get_corpora.py's downloads (not shared)

# ---- the analysis and the scripts ----
CODING = p('analysis', '4-coding')
TO_TXT = p('scripts', 'collect', 'to_txt.py')               # the text extraction other scripts reuse
