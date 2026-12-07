"""Send the PDF papers to a local GROBID 0.9.1 service and save its TEI XML output in papers/grobid/.

GROBID must be running on port 8070. Start it in WSL (Ubuntu) with:
  cd ~/grobid/grobid-0.9.1 && ~/grobid/jdk/bin/java -Xmx1500m --add-opens java.base/java.lang=ALL-UNNAMED \
     -jar grobid-service/build/libs/grobid-service-0.9.1-onejar.jar server grobid-home/config/grobid.yaml
(GROBID 0.9.1 built from source with Eclipse Temurin JDK 21; standard CRF models.) Settings: full-text
processing, no consolidation against external databases (nothing leaves the computer), no sentence
segmentation, no coordinates. The TEI files are then read by extract_papers.py.
Supplementary material is excluded from the corpus, so each PDF is processed only up to the page before its
supplement or appendix begins (the first page after page 3 whose top line is "Supplementary Information",
"Appendix" etc.), using GROBID's own start/end page parameters. This also keeps the 140-page biomolecular
report within the memory available.
Run:  python grobid_pdfs.py
"""
import glob, os, re, urllib.request, uuid, warnings
warnings.filterwarnings('ignore')
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
RAW = os.path.join(paths.PAPERS, 'raw')
OUT = os.path.join(paths.PAPERS, 'grobid')
URL = 'http://localhost:8070/api/processFulltextDocument'
COPIES = ['labor-market-impacts', 'economic-index-march-2026-report', 'anthropic-economic-index-january-2026-report',
          '81k-economics', 'claude-code-expertise', 'economic-index-june-2026-report', 'project-swap',
          'what-work-can-robots-do', 'ai-expectations-gap', 'employment-at-anthropic', 'how-researchers-use-claude',
          'working-with-ai', 'reviewing-the-evidence-on-worker-retraining']
FIELDS = {'consolidateHeader': '0', 'consolidateCitations': '0', 'consolidateFunders': '0',
          'includeRawCitations': '0', 'segmentSentences': '0'}


def last_main_page(pdf_path):
    """Last page (1-based) before the supplement/appendix starts, or -1 for the whole document."""
    for i, page in enumerate(pymupdf.open(pdf_path)):
        if i > 2 and re.search(r'^\s*(Supplementary (Information|Materials?|Figures|Note|Text)|Supporting Information|'
                               r'Appendix|Appendices)\b', page.get_text()[:300], re.I | re.M):
            return i
    return -1


def post(pdf_path):
    """multipart/form-data POST with the PDF as "input" (standard library only)."""
    b = uuid.uuid4().hex
    fields = dict(FIELDS, start='-1', end=str(last_main_page(pdf_path)))
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items()]
    parts.append(f'--{b}\r\nContent-Disposition: form-data; name="input"; filename="paper.pdf"\r\n'
                 f'Content-Type: application/pdf\r\n\r\n'.encode() + open(pdf_path, 'rb').read() + b'\r\n')
    data = b''.join(parts) + f'--{b}--\r\n'.encode()
    req = urllib.request.Request(URL, data=data, headers={'Content-Type': f'multipart/form-data; boundary={b}'})
    with urllib.request.urlopen(req, timeout=900) as r:
        return r.read()


os.makedirs(OUT, exist_ok=True)
for pdf in sorted(glob.glob(os.path.join(RAW, '*.pdf'))):
    name = os.path.basename(pdf)[:-4]
    if any(name.endswith(c) for c in COPIES):
        continue
    xml = post(pdf)
    open(os.path.join(OUT, name + '.tei.xml'), 'wb').write(xml)
    print(f'{name[:60]:60} pages to {last_main_page(pdf):>3}  {len(xml):9} bytes')
