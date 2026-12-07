# Anthropic's research page, 7 December 2026

A dated copy of https://www.anthropic.com/research, the index page of Anthropic's research articles, kept as the
record for citations: if the page changes, the wording quoted in the article can still be checked here.

**This is the one exception** to the repository's rule that archived web pages are not redistributed (the articles
themselves are not shared; see [WITHHELD.md](../../WITHHELD.md)). It is a single public index page, kept so that a
citation stays verifiable.

| File | What it is |
|---|---|
| [`research-2026-12-07.html`](research-2026-12-07.html) | the page exactly as the server sent it on 7 Dec 2026 at 22:55 UTC (HTTP 200), decompressed, not edited |
| [`research-2026-12-07.txt`](research-2026-12-07.txt) | its visible text, one line per piece of text, made by [`research_page_text.py`](../../scripts/collect/research_page_text.py) (scripts, styles and icons removed; whitespace collapsed; nothing else changed) |
| [`manifest.csv`](manifest.csv) | URL, retrieval time, HTTP status, size and SHA-256 of both files |

The HTML is a single line, so quotations are best linked in the `.txt` version, which GitHub shows with line numbers.
For example, line 9 holds the page's description of the research teams:

> Our research teams study the inner workings of AI models, stress-test their limits, and track their effects in the
> real world.

To link to a line, open the `.txt` file on GitHub, click the line number, and copy the address; press `y` first to
get a permanent link to this exact version of the file.

The page loads its styling and images from anthropic.com, so the `.html` opened offline looks plain; its text is
complete. Some parts appear twice in the text version (the team cards are repeated for the page's carousel). The
page counts 217 articles but lists only the 24 most recent (7 Dec back to 13 Oct 2026); the rest load when a reader
asks for more.

**Check a file:** `Get-FileHash .\research-2026-12-07.html -Algorithm SHA256` (Windows PowerShell) or
`shasum -a 256 research-2026-12-07.html` (macOS, Linux), and compare with `manifest.csv`.
