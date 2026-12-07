"""Reading MFTE 1.6.0.2's output (Le Foll & Shakir 2025) for the main analysis.

Since 2026-11-29 the three semantic classes the chapter uses and MAT does not count - communication verbs,
place nouns, time adjectives - come from MFTE's published word lists (Biber 2006 classes) instead of word
lists built for this study. MFTE was run on every corpus in WSL (proposals/mfte/: run_split.sh, run_batches.sh;
proposals/README.txt item 5); its tables and tagged files are in proposals/mfte/output/<corpus>/.

  rates(folder)        per-text rates per 1,000 words of the MFTE tags in MAIN_TAGS, for the corpus whose MAT
                       folder is `folder` (columns renamed to the main analysis's names)
  tagged_texts(name)   (text, tokens) for every text of an MFTE corpus, its parts joined in order; each token is
                       (word, set of tags)
"""
import glob, os, re
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(HERE, 'proposals', 'mfte', 'output')
MAIN_TAGS = {'COMM': 'vb_comm', 'NNPLACE': 'nn_place', 'JJTIME': 'jj_time'}


TEAMS = ('alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering')


def corpus_name(folder):
    """MFTE output name for a corpus folder. Whole folder paths are matched (not fragments such as "/deepmind",
    which also occurs in comparison/trafilatura/deepmind), and an unknown folder, or one whose MFTE output does not
    exist, stops the run (since 2026-12-02)."""
    p = os.path.normpath(os.path.abspath(folder)).replace('\\', '/')
    parts = p.split('/')
    if parts[-3:-1] == ['comparison', 'trafilatura']:
        name = 'traf_' + parts[-1]
    elif parts[-2:] == ['Anthropic corpus 2024-25', 'txt']:
        name = 'anthropic_2024_25'
    elif parts[-2:] == ['comparison', 'eurekalert']:
        name = 'spr'
    elif parts[-2:] == ['comparison', 'micusp']:
        name = 'micusp'
    elif parts[-3:] in (['comparison', 'papers', 'txt'], ['comparison', 'deepmind', 'txt'], ['comparison', 'openai', 'txt']):
        name = parts[-2]
    elif parts[-2] == 'txt' and parts[-1] in TEAMS:
        name = 'anthropic'
    else:
        raise ValueError(f'no MFTE corpus for {folder}')
    if not os.path.exists(os.path.join(OUTPUT, name, 'Statistics')):
        raise ValueError(f'no MFTE output for {folder} (expected {os.path.join(OUTPUT, name)})')
    return name


def rates(folder):
    name = corpus_name(folder)
    df = pd.read_csv(os.path.join(OUTPUT, name, 'Statistics', 'counts_word-based_normed.csv'))
    df['Filename'] = df['Filename'].astype(str).str.replace(r'\.txt$', '', regex=True)
    out = df[['Filename']].copy()
    for tag, col in MAIN_TAGS.items():
        out[col] = df[tag] * 10 if tag in df else 0.0          # MFTE: per 100 words -> per 1,000 words
    return out


def words(name):
    """MFTE's word count per text (the denominator of its per-word rates)."""
    df = pd.read_csv(os.path.join(OUTPUT, name, 'Statistics', 'counts_raw.csv'))
    return dict(zip(df['Filename'].astype(str).str.replace(r'\.txt$', '', regex=True), df['Words']))


def tagged_texts(name):
    """Yield (text, tokens) per text; tokens are (word, set of tags), parts of split texts joined in order."""
    files = sorted(glob.glob(os.path.join(OUTPUT, name, 'MFTE_Tagged', '*.txt')))
    by_text = {}
    for f in files:
        by_text.setdefault(re.sub(r'(__part\d+)?\.txt$', '', os.path.basename(f)), []).append(f)
    for text, parts in sorted(by_text.items()):
        toks = []
        for f in sorted(parts):
            for line in open(f, encoding='utf-8').read().split('\n'):
                bits = line.split(' ')
                if '_' in bits[0]:
                    word, tag = bits[0].rsplit('_', 1)
                    toks.append((word, {tag, *bits[1:]}))
        yield text, toks
