# Anthropic research corpus: reference copies

115 articles from Anthropic's research teams, published between 27 November 2025 and 27 November 2026, from the
team pages:

- https://www.anthropic.com/research/team/alignment
- https://www.anthropic.com/research/team/economics
- https://www.anthropic.com/research/team/frontier-red-team
- https://www.anthropic.com/research/team/interpretability
- https://www.anthropic.com/research/team/societal-impacts
- https://www.anthropic.com/science (Science team)
- https://www.anthropic.com/engineering (Engineering team)

The team pages show at most 24 articles, so four older Frontier Red Team articles (December 2025 – January 2026)
were found through https://www.anthropic.com/sitemap.xml and added.

Each `.html` file is the page exactly as the server sent it, saved byte for byte with curl and not edited in any
way. The pages load their styling, images and interactive parts from anthropic.com, so opened offline they may look
plain or incomplete. The article text is in the file either way. The pages themselves are not in the public
repository ([WITHHELD.md](../../../WITHHELD.md)); [`fetch_pages.py`](../../../scripts/collect/fetch_pages.py)
downloads them again and checks each against its SHA-256.

File names: `<publication date> <last part of the web address>.html`

## manifest.csv

[`manifest.csv`](manifest.csv) lists, for every file:

| Column | Contents |
|---|---|
| `file` | file name |
| `date` | publication date (from the article's own header; for the three pages without one, the date shown on the team page) |
| `title` | article title |
| `folder` | team the article is attributed to in its own header. Pages with no team: "anthropic institute", "constitution", "misc" |
| `url` | the article's web address (its canonical link) |
| `final_url` | the address after any redirect |
| `retrieved` | when the file was downloaded |
| `http_status` | the server's response (200 = OK) |
| `bytes` | file size |
| `sha256` | checksum; recompute it to confirm a file hasn't been changed |

## Notes

- Articles listed on more than one team page appear once, under the team named in the article itself.
- "The AI Fluency Index" now redirects from anthropic.com to Claude Academy (academy.claude.com); this copy is from
  there.
- Web pages change over time. These copies show the pages as they were on the retrieval date in `manifest.csv`.
- Not included: a later sweep of the whole sitemap (28 Nov 2026) found two more research articles from the same
  year that are on no team page and name no team:
  - https://www.anthropic.com/research/accelerating-scientific-research, "How scientists use Claude to accelerate
    research" (15 Jan 2026)
  - https://www.anthropic.com/research/claude-discovers-novel-enzyme-system, "Claude discovers a novel enzyme
    system" (23 Sep 2026)

  Under the corpus rule they would be "misc" and outside the analysis, so the analysed corpus (the 110
  team-attributed articles) is unaffected.
- The analysis uses cleaned copies of the 110 team-attributed articles (`../html/<team>/` and `../txt/<team>/`);
  see the [corpus README](../../README.md).

## Checking a file

Windows PowerShell:

```powershell
Get-FileHash ".\2026-10-27 agents-judgment-calls.html" -Algorithm SHA256
```

macOS or Linux:

```bash
shasum -a 256 "2026-10-27 agents-judgment-calls.html"
```
