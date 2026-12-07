"""Re-download the archived web pages from a manifest, for rebuilding the corpora from a clone (2026-12-02).

The pages themselves are not shared (WITHHELD.md); every manifest lists each page's address, file name
and the SHA-256 of the copy that was analysed. This script downloads each page once, politely (one request per second,
a plain client name, no retries against refusals), saves it under the manifest's file name, and compares its SHA-256:
  same      the page is byte for byte the one analysed
  changed   the site now serves a different page (pages change over time; the analysis used the archived copy)
  failed    not available (removed, moved, or the site refuses automated access - this script does not work around that)
Manifests:
  corpus/anthropic-2025-26/reference-html/manifest.csv   the 110 Anthropic articles (main corpus; file, url, sha256)
  corpus/anthropic-2024-25/reference-html/manifest.csv   the earlier year
  corpus/peer-labs/deepmind/raw/manifest.csv            DeepMind (slug, url, sha256; saved as <slug>.html)
  corpus/peer-labs/openai/raw/manifest.csv              OpenAI (slug, url, sha256)
Only rows that were downloaded originally (a sha256 is recorded) are fetched. Existing files are not overwritten.
Run from the project root:  python scripts/collect/fetch_pages.py corpus/anthropic-2025-26/reference-html/manifest.csv
Then, for the main corpus: python scripts/collect/clean_html.py --write (page -> article; it checks the result against the texts
analysed only if those exist) and python scripts/collect/to_txt.py; for the others, the extraction scripts in scripts/collect/.
"""
import csv, hashlib, os, sys, time, urllib.request

def main(manifest):
    folder = os.path.dirname(os.path.abspath(manifest))
    rows = [r for r in csv.DictReader(open(manifest, encoding='utf-8-sig')) if (r.get('sha256') or '').strip()]
    counts = {'same': 0, 'changed': 0, 'failed': 0, 'kept (already here)': 0}
    for r in rows:
        name = r.get('file') or (r['slug'] + '.html')
        path = os.path.join(folder, name)
        if os.path.exists(path):
            counts['kept (already here)'] += 1; continue
        try:
            req = urllib.request.Request(r['url'], headers={'User-Agent': 'corpus-rebuild/1.0 (research; one request per second)'})
            data = urllib.request.urlopen(req, timeout=30).read()
        except Exception as e:
            counts['failed'] += 1; print(f'failed   {name}: {e}'); time.sleep(1); continue
        open(path, 'wb').write(data)
        same = hashlib.sha256(data).hexdigest() == r['sha256'].strip().lower()
        counts['same' if same else 'changed'] += 1
        if not same: print(f'changed  {name}')
        time.sleep(1)
    print(f'{len(rows)} pages in {manifest}: ' + ', '.join(f'{k} {v}' for k, v in counts.items()))

if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
