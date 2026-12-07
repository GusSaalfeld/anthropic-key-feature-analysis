"""Download the research papers and technical reports that Anthropic research articles link to as their
full write-up ("Read the paper", "Read the technical report", "our paper"...), for a paired comparison:
the same research, by the same organisation, written for an expert audience.

Saves every file unmodified in corpus/research-papers/raw/ and lists it in corpus/research-papers/raw/manifest.csv
(article, url, file, retrieved, http status, bytes, sha256). Files that fail are listed with their error,
so they can be downloaded by hand. Requests are spaced 3 seconds apart (arXiv's guidance for scripts).

Run:  python scripts/collect/collect_papers.py
"""
import csv, hashlib, os, time, urllib.request, urllib.error
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
RAW = os.path.join(paths.PAPERS, 'raw')
UA = {'User-Agent': 'Mozilla/5.0 (corpus research script; low request rate)'}

# (article file stem, URL of the linked full write-up). arXiv papers are fetched as arXiv's HTML version
# (cleaner text than PDF) with the PDF as a fallback. "Read in PDF" links (PDF copies of the article
# itself) are checked separately and only kept if they are a different, longer document.
CANDIDATES = [
    ('2026-01-09 next-generation-constitutional-classifiers', 'arxiv:2601.04603'),
    ('2026-01-19 assistant-axis', 'arxiv:2601.10387'),
    ('2026-01-28 disempowerment-patterns', 'arxiv:2601.19062'),
    ('2026-01-29 AI-assistance-coding-skills', 'arxiv:2601.20245'),
    ('2026-03-13 diff-tool', 'arxiv:2602.11729'),
    ('2026-10-16 designing-efficient-quantum-circuits', 'arxiv:2610.22367'),
    ('2026-05-22 exploit-evals', 'arxiv:2605.11086'),
    ('2026-06-08 agents-in-biology', 'arxiv:2606.06749'),
    ('2026-01-14 property-based-testing', 'arxiv:2510.09907'),
    ('2026-04-02 emotion-concepts-function', 'https://transformer-circuits.pub/2026/emotions/index.html'),
    ('2026-05-07 natural-language-autoencoders', 'https://transformer-circuits.pub/2026/nla/index.html'),
    ('2026-07-06 global-workspace', 'https://transformer-circuits.pub/2026/workspace/index.html'),
    ('2026-08-28 automated-researchers-mitigate-alignment-failures', 'https://assets.claude.com/7b1c44894e980876479947dcdd40716278aeeffd.pdf'),
    ('2026-10-27 agents-judgment-calls', 'https://assets.claude.com/519c17a5d23a794e8b6d50a854048d0b61e0d73a.pdf'),
    ('2026-10-20 claude-scorpion-toxin-binder-design', 'https://assets.claude.com/31ac578806cffd8b3d92d8affe6edc4c04d502e1.pdf'),
    ('2026-11-02 provable-inference', 'https://www.anthropic.com/document/flashprove-technical-report'),
    ('2026-07-28 discovering-cryptographic-weaknesses', 'https://anthropic.com/document/hawk_key_recovery.pdf'),
    ('2026-08-10 riemann-zeta', 'https://assets.claude.com/95c246936988e43127bc6b2ceb7077c1dad2d68e.pdf'),
    ('2026-08-18 Claude-accelerates-protein-design', 'https://assets.claude.com/30bf50e22a01388bb29bf077ee3f244531594b7a.pdf'),
    ('2026-09-17 claude-uplifts-biomolecular-modeling', 'https://assets.claude.com/e96b5807039a88168733d9687afe41dfbbd5de13.pdf'),
    ('2026-10-27 early-progress-drug-development', 'https://assets.claude.com/52e1f5d50c47ca3818f56704c27cf19e59b62e77.pdf'),
    ('2026-11-04 investigating-vault-particles-with-claude', 'https://www.biorxiv.org/content/10.64898/2026.11.04.764334v1.full.pdf'),
    # PDF versions linked as "Read in PDF" / "Download the report": kept only if not a copy of the article
    ('2026-03-05 labor-market-impacts', 'https://assets.claude.com/2b5bbaf2c1eb81dbf6e6fb813c1a24e35a64d376.pdf'),
    ('2026-03-24 economic-index-march-2026-report', 'https://assets.claude.com/4053bf3440c0c85b8852052770c5b4cf882689c3.pdf'),
    ('2026-01-15 anthropic-economic-index-january-2026-report', 'https://assets.claude.com/096d94c1a91c6480806d8f24b2344c7e2a4bc666.pdf'),
    ('2026-04-22 81k-economics', 'https://assets.claude.com/3a8d990bc90098038eabd77b0d12ff636ed58d50.pdf'),
    ('2026-06-16 claude-code-expertise', 'https://assets.claude.com/433472e34b60db1a52ebf0b8c6600f057b6908c5.pdf'),
    ('2026-06-26 economic-index-june-2026-report', 'https://assets.claude.com/9e0eadc8097864886c5d5060ebb1f89b02ea29d6.pdf'),
    ('2026-08-12 reviewing-the-evidence-on-worker-retraining', 'https://assets.claude.com/169e4adceebbab066b91e0b45127d73cb2bda24b.pdf'),
    ('2026-09-24 project-swap', 'https://assets.claude.com/3818cf6119b88f9714d995f6549fa8aac0bd5ab5.pdf'),
    ('2026-09-30 what-work-can-robots-do', 'https://assets.claude.com/401a473469db99fd39bba1ca6d9a5653a70e2f12.pdf'),
    ('2026-10-16 ai-expectations-gap', 'https://assets.claude.com/a28f24814c56e2834a3eae7b13946f19d3e97ec4.pdf'),
    ('2026-10-16 employment-at-anthropic', 'https://assets.claude.com/72628f1863c53432195db83279252dfd2cb53158.pdf'),
    ('2026-11-05 how-researchers-use-claude', 'https://assets.claude.com/6e7c6446c0d8405dba73b91dabd36aac069dea2e.pdf'),
    ('2026-11-23 working-with-ai', 'https://assets.claude.com/0cb09418f04d09baf72922e53a3f17383ef838c9.pdf'),
]


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.geturl(), r.headers.get('Content-Type', ''), r.read()


def main():
    os.makedirs(RAW, exist_ok=True)
    out = []
    for stem, src in CANDIDATES:
        urls = [f'https://arxiv.org/html/{src[6:]}', f'https://arxiv.org/pdf/{src[6:]}'] if src.startswith('arxiv:') else [src]
        rec = {'article': stem, 'url': urls[0], 'file': '', 'retrieved': '', 'http_status': '', 'bytes': '', 'sha256': '', 'error': ''}
        for url in urls:
            time.sleep(3)
            try:
                status, final, ctype, data = fetch(url)
            except urllib.error.HTTPError as e:
                rec.update(url=url, http_status=e.code, error=f'HTTP {e.code}')
                continue
            except Exception as e:                                   # network errors, timeouts
                rec.update(url=url, error=type(e).__name__ + ': ' + str(e)[:80])
                continue
            is_pdf = data[:5] == b'%PDF-' or 'pdf' in ctype
            if not is_pdf and b'<html' not in data[:3000].lower() and b'<!doctype' not in data[:3000].lower():
                rec.update(url=url, error=f'unexpected content type {ctype}')
                continue
            if not is_pdf and (b'Just a moment' in data[:5000] or b'challenge-platform' in data):
                rec.update(url=url, error='bot check page (download by hand)')
                continue
            name = stem + ('.pdf' if is_pdf else '.html')
            open(os.path.join(RAW, name), 'wb').write(data)
            rec.update(url=url, file=name, http_status=status, bytes=len(data), error='',
                       sha256=hashlib.sha256(data).hexdigest(),
                       retrieved=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'))
            break
        out.append(rec)
        print(f'{stem[:55]:55} {rec["file"][-5:] or "-":6} {rec["bytes"] or "":>9} {rec["error"]}')
    with open(os.path.join(RAW, 'manifest.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)


if __name__ == '__main__':
    main()
