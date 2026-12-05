r"""Two press-release variants for validity checks (not part of the main corpora).

1. eurekalert_raw\  - the SAME 2,943 releases as eurekalert\, but NOT cleaned: title + the dataset's full text.
   Batchelor & Smith (2026, ch. 8) describe their cleaning as removing whole items only ("picture/video articles,
   duplicated texts, and texts less than 300 words or longer than 2,000 words"), so their texts most likely kept
   boilerplate (metadata block, contacts, "About <institution>"). This variant tests whether that explains the two
   chapter features that do not replicate (common nouns, present tense). The dataset's texts are not the full web
   pages the chapter scraped (no EurekAlert! disclaimer, for example): 669 words on average, against the chapter's
   700, so this is the closest approximation the data allow.

2. eurekalert_ai\  - press releases ABOUT AI, to test whether the themes reflect Anthropic's register or writing
   about AI. Same rules as the main sample (paper year 2021-2022, release ID below 975,000, duplicates removed,
   300-2,000 words), then topic: the paper's title or abstract AND the release's title mention artificial
   intelligence or machine learning (AI, machine/deep learning, neural networks, language models, reinforcement
   learning, computer vision, natural language processing, chatbots, generative models). Releases already in the
   main sample are left out. Cleaned with exactly the main sample's prose-only cleaning (clean_eurekalert.py).

    python build_spr_variants.py <folder with part0.parquet and part1.parquet>
Writes eurekalert_raw\, eurekalert_ai\, eurekalert_ai_sample.csv, eurekalert_ai_removed.csv.
The dataset states no licence: analysis only, do not redistribute.
"""
import os, re, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
code = open(os.path.join(HERE, 'clean_eurekalert.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(HERE, 'clean_eurekalert.py')}
sys.argv = [sys.argv[0], src]
exec(code.split('sample = pd.read_csv(SAMPLE')[0], ns)          # clean(), to_ascii(), words() - the same cleaning
clean, to_ascii, words = ns['clean'], ns['to_ascii'], ns['words']

data = pd.concat([pd.read_parquet(os.path.join(src, f'part{i}.parquet')) for i in (0, 1)]).drop_duplicates('eurekaalert_id')
data['file_id'] = data['eurekaalert_id'].astype(str)
main = pd.read_csv(os.path.join(HERE, 'eurekalert_sample.csv'), dtype={'file_id': str})


def raw_text(r):
    raw = to_ascii(r['eurekaalert_text'])
    raw = '\n'.join(re.sub(r'[ \t]+', ' ', l).strip() for l in raw.split('\n'))
    return to_ascii(r['eurekaalert_title'] or '').strip(), raw


# 1. the main sample, uncleaned
out = os.path.join(HERE, 'eurekalert_raw'); os.makedirs(out, exist_ok=True)
n_w = []
for _, r in data[data['file_id'].isin(set(main['file_id']))].iterrows():
    title, raw = raw_text(r)
    open(os.path.join(out, f"{r['file_id']}.txt"), 'w', encoding='ascii', newline='\r\n').write((title + '\n\n' if title else '') + raw + '\n')
    n_w.append(words(raw))
print(f'eurekalert_raw: {len(n_w)} releases, mean {sum(n_w) / len(n_w):.0f} words (chapter 700)')

# 2. releases about AI
TOPIC = re.compile(r'\b(artificial intelligence|machine[- ]learning|deep[- ]learning|neural networks?|language models?'
                   r'|reinforcement learning|computer vision|natural language processing|chatbots?|generative (?:ai|models?))\b', re.I)
is_ai = lambda s: bool(TOPIC.search(s) or re.search(r'\bAI\b', s))
year = pd.to_numeric(data['publication_year'], errors='coerce')
pool = data[year.isin([2021, 2022]) & (pd.to_numeric(data['eurekaalert_id'], errors='coerce') < 975000)]
pool = pool.drop_duplicates('eurekaalert_text')
pool = pool[pool['eurekaalert_text'].fillna('').str.split().str.len().between(300, 2000)]
paper = pool['publication_title'].fillna('') + ' ' + pool['publication_abstract'].fillna('')
ai = pool[paper.apply(is_ai) & pool['eurekaalert_title'].fillna('').apply(is_ai) & ~pool['file_id'].isin(set(main['file_id']))]
out = os.path.join(HERE, 'eurekalert_ai'); os.makedirs(out, exist_ok=True)
log, rows, before, after = [], [], 0, 0
for _, r in ai.iterrows():
    title, raw = raw_text(r)
    _, kept, removed = clean((title or 'x') + '\n' + raw)
    open(os.path.join(out, f"{r['file_id']}.txt"), 'w', encoding='ascii', newline='\r\n').write(
        (title + '\n\n' if title else '') + '\n\n'.join(kept) + '\n')
    before += words(raw); after += words('\n'.join(kept))
    log += [{'file_id': r['file_id'], 'removed': k, 'words': words(t), 'text': t[:500]} for k, t in removed]
    rows.append({'file_id': r['file_id'], 'eurekaalert_title': r['eurekaalert_title'], 'paper_year': r['publication_year'],
                 'doi': r['doi'], 'publication_source': r['publication_source'], 'words': words(raw),
                 'url': f"https://www.eurekalert.org/news-releases/{r['file_id']}"})
pd.DataFrame(rows).to_csv(os.path.join(HERE, 'eurekalert_ai_sample.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(log).to_csv(os.path.join(HERE, 'eurekalert_ai_removed.csv'), index=False, encoding='utf-8-sig')
print(f'eurekalert_ai: {len(rows)} releases (pool {len(pool)}); words {before} -> {after} '
      f'({100 * (before - after) / before:.1f}% removed by the prose-only cleaning); mean {after / len(rows):.0f}')
