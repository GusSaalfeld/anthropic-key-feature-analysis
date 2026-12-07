"""How much of the coded features sits inside HTML blockquotes in Anthropic's articles (2026-12-05).

Text extraction keeps the words of a <blockquote> but not the fact that they are quoted, so a quoted expert's
"we" or "will" reads as the writer's own on the coding sheets (found with we id 230). This counts, for the 110
articles: first-person pronouns and prediction modals inside blockquotes against all of them in the analysed text,
and which sampled will/we rows fall inside a blockquote. Only the 7 teams' folders (the study corpus).

Reads corpus/anthropic-2025-26/reference-html/ (unmodified pages), .../txt/ and analysis/4-coding/will-we/will_we_sample.csv. Writes
analysis/4-coding/blockquote_check.txt. Run from the repository root: python scripts/coding/blockquote_check.py
"""
import csv
import glob
import os
import re
from html.parser import HTMLParser

FIRST = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves"}
MODAL = {"will", "would", "shall", "wo", "'ll", "'d"}


class Quotes(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth, self.parts, self.cur = 0, [], []

    def handle_starttag(self, tag, attrs):
        if tag == "blockquote":
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == "blockquote" and self.depth:
            self.depth -= 1
            if not self.depth:
                self.parts.append(" ".join(self.cur)); self.cur = []

    def handle_data(self, data):
        if self.depth:
            self.cur.append(data)


def tokens(text):
    text = text.replace("’", "'").replace("‘", "'")
    text = re.sub(r"(\w)n't\b", r"\1 n't", text)            # won't -> wo n't, as the tagger splits it
    text = re.sub(r"(\w)('ll|'d)\b", r"\1 \2", text)
    return re.findall(r"'ll|'d|n't|[A-Za-z]+", text.lower())


def count(text):
    t = tokens(text)
    return sum(w in FIRST for w in t), sum(w in MODAL for w in t)


def norm(text):
    text = re.sub(r"-[LR][RC]B-|``|''", " ", text).replace("’", "'")
    return re.sub(r"[^a-z0-9]", "", text.lower())


TEAMS = ["alignment", "economics", "frontier red team", "interpretability", "societal impacts", "science", "engineering"]
txt = {os.path.splitext(os.path.basename(p))[0]: p for t in TEAMS for p in glob.glob(os.path.join("corpus", "anthropic-2025-26", "txt", t, "*.txt"))}
quotes, tot_f, tot_m, in_f, in_m, with_bq, opens_mark = {}, 0, 0, 0, 0, 0, 0
for stem, path in sorted(txt.items()):
    with open(path, encoding="utf-8") as f:
        a, b = count(f.read())
    tot_f += a; tot_m += b
    html = os.path.join("corpus", "anthropic-2025-26", "reference-html", stem + ".html")
    if not os.path.exists(html):
        continue
    p = Quotes()
    with open(html, encoding="utf-8", errors="replace") as f:
        p.feed(f.read())
    quotes[stem] = p.parts
    if p.parts:
        with_bq += 1
        opens_mark += sum(q.strip()[:1] in "\"“" for q in p.parts)
        for q in p.parts:
            a, b = count(q)
            in_f += a; in_m += b

nq = sum(len(v) for v in quotes.values())
rows = []
with open(os.path.join("analysis", "4-coding", "will-we", "will_we_sample.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["corpus"] != "Anthropic" or not quotes.get(r["article"]):
            continue
        m = re.search(r"\[\[(.+?)\]\]", r["line"])
        before, after = norm(r["line"][:m.start()])[-25:], norm(r["line"][m.end():])[:25]
        key = before + norm(m.group(1)) + after
        if any(key in norm(q) for q in quotes[r["article"]]):
            rows.append((int(r["id"]), r["feature"], r["token"], r["article"]))

out = [
    "Coded features inside HTML blockquotes, Anthropic's articles (scripts/coding/blockquote_check.py, 2026-12-05)",
    "",
    f"articles: {len(txt)} with text, {len(quotes)} with a reference page; {with_bq} contain blockquotes ({nq} blockquotes,"
    f" {opens_mark} of them open with a quotation mark)",
    f"first-person pronouns inside blockquotes: {in_f} of {tot_f} ({100 * in_f / tot_f:.1f}%)",
    f"prediction modals inside blockquotes:     {in_m} of {tot_m} ({100 * in_m / tot_m:.1f}%)",
    "",
    "Sampled will/we rows (Anthropic) inside a blockquote, by sheet id:",
] + [f"  {i} {feat} [[{tok}]]  {art}" for i, feat, tok, art in sorted(rows)] + (
    [] if rows else ["  none"]) + [
    "",
    "Counts use the tagger's word lists approximately (contractions split as the tagger splits them); they are for",
    "sizing the problem, not exact tagger counts.",
]
with open(os.path.join("analysis", "4-coding", "blockquote_check.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out) + "\n")
print("\n".join(out))
