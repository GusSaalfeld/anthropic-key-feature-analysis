"""The final will/we codes for the reported shares (2026-12-05), one per sampled token, with where each comes from.

will (codebook 2.2), sheet order:
  rows 1-74    pilot: the author's reconciled pilot code where it equals Claude's 2.2 code ("pilot, both"); where
               they differ, the resolution in pilot_differences.csv ("pilot, resolved")
  rows 75-124  second coding: both coders' code where they agree ("both"); the reconciliation where they disagree
               ("reconciled", will_reconciliation.csv); Claude's code where the author was unsure
               ("Claude only")
  rows 125-150 Claude's 2.2 code ("Claude only")
we (codebook 2.4), sheet order:
  rows 1-75    both coders' code where they agree; the reconciliation otherwise (we_reconciliation.csv)
  rows 76-150  Claude's 2.4 code ("Claude only")
Then any change in final_code_changes.csv (rules added after the coding) is applied last ("changed by rule").
Output: analysis/4-coding/will-we/codes_final.txt (id code source). Run from the repository root:
python scripts/coding/make_final_codes.py
"""
import csv
import os
import sys

H = V2 = os.path.join("analysis", "4-coding", "will-we")          # the codes, sheets and reconciliations


def codes(name):
    with open(os.path.join(H, name), encoding="utf-8") as f:
        return dict(l.split()[:2] for l in f if l[:1].isdigit())


def sheet(name, col):
    with open(os.path.join(V2, name), encoding="utf-8-sig", newline="") as f:
        return [(r["id"], r[col].strip()) for r in csv.DictReader(f)]


def recon(name, col="resolved"):
    with open(os.path.join(V2, name), encoding="utf-8-sig", newline="") as f:
        return {r["id"]: r[col] for r in csv.DictReader(f)}


final, problems = [], []
# ---- will
ws = sheet("will_coding_sheet.csv", "your code (S/D/R/X/?)")
pilot = dict(sheet("will_pilot_reconciled.csv", "your code (S/D/R/X/?)"))
c21, c22, wrec = codes("codes_claude_will_v2_1.txt"), codes("codes_claude_will_v2_2_rest.txt"), recon("will_reconciliation.csv")
pdiff = recon("pilot_differences.csv") if os.path.exists(os.path.join(V2, "pilot_differences.csv")) else {}
for i, (id_, u) in enumerate(ws, 1):
    if 75 <= i <= 124:
        c = c21[id_]
        if u in "SDRX" and u and u == c: final.append((id_, c, "both"))
        elif u in "SDRX" and u: final.append((id_, wrec[id_], "reconciled"))
        else: final.append((id_, c, "Claude only (second coder unsure)"))
    else:
        k = c22[id_]
        if i <= 74:
            p = pilot[id_]
            if p == k: final.append((id_, k, "pilot, both"))
            elif id_ in pdiff: final.append((id_, pdiff[id_], "pilot, resolved"))
            else: problems.append((i, id_, p, k)); final.append((id_, k, "pilot, UNRESOLVED"))
        else:
            final.append((id_, k, "Claude only"))
# ---- we
es = sheet("we_coding_sheet.csv", "your code (F/N/Q/X/?)")
cdev, ctest, c24, erec = codes("codes_claude_we_v2_1.txt"), codes("codes_claude_we_test.txt"), codes("codes_claude_we_v2_4_rest.txt"), recon("we_reconciliation.csv")
for i, (id_, u) in enumerate(es, 1):
    if i <= 75:
        c = (cdev if i <= 50 else ctest)[id_]
        if u == c and u in "FNQX" and u: final.append((id_, c, "both"))
        else: final.append((id_, erec[id_], "reconciled"))
    else:
        final.append((id_, c24[id_], "Claude only"))

with open(os.path.join(V2, "final_code_changes.csv"), encoding="utf-8-sig", newline="") as f:
    changes = {r["id"]: r for r in csv.DictReader(f)}
for j, (id_, c, s) in enumerate(final):
    if id_ in changes:
        assert changes[id_]["from"] in (c, "?"), (id_, c)
        final[j] = (id_, changes[id_]["to"], s + ", changed by rule")
assert len(final) == 300 and len({f[0] for f in final}) == 300
with open(os.path.join(H, "codes_final.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("# Final will/we codes for the reported shares (make_final_codes.py; will codebook 2.2, we codebook 2.4).\n"
            "# Format: id code source\n")
    for id_, c, s in final:
        f.write(f"{id_} {c} {s}\n")
from collections import Counter
print(Counter(s for _, _, s in final))
for p in problems:
    print("pilot row %d id %s: author's reconciled %s, Claude 2.2 %s" % p)
