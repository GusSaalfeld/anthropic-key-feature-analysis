# Supporting comparisons

The themes are defined by the core comparison only: Anthropic's articles against science press releases and student
science reports (`../1-core/`). The comparisons here test the themes; they never define them. Each asks one question:

| Comparison | Question | Where |
|---|---|---|
| Anthropic vs Google DeepMind and OpenAI (same year) | Is a theme Anthropic's own, or shared by AI-lab research writing? | [`peer-labs/`](peer-labs/): `peer_lab_checks.txt` (with and without announcements), [`prespecified-checks.md`](peer-labs/prespecified-checks.md); figure 5 |
| Anthropic 2025–26 vs Anthropic 2024–25 | Is the style stable from one year to the next? | the comparison "Anthropic vs Anthropic 2024-25" in `../1-core/key_features.txt`, `all_features.csv` and `theme-tables.md`; figure 6 |
| Each article vs the research paper it reports (20 pairs) | What changes when the same research, by the same organisation, is written up for the web? | [`research-papers/`](research-papers/): `paired_article_vs_paper.csv`; figure 4 |
| Anthropic vs 460 press releases about AI | Are the themes Anthropic's register, or what writing about AI looks like? | [`topic-check/`](topic-check/): `spr_variant_checks.txt` (part B; *frozen*) |

The checks were written down with their decision rules before their results were seen
([`prespecified-checks.md`](peer-labs/prespecified-checks.md), checks A–E). The figures are in `../1-core/figures/`.
