"""Sort datascan hits: python -m discovery.arrays.triage ds1.json [ds2.json ...] --out triage.json

Output keys (each a list):
  range    -- [anum, stated_start, first n from which the recurrence residual (true DATA plugged in)
              is 0 to the end of DATA, last DATA index, #nonzero residuals, text]: holds within DATA
              from some n on, but the stated "for n>k" is earlier (needs >= 8 clean terms at the end).
  fail_late -- [anum, stated_start, first nonzero residual indices, last DATA index, text]:
              residual nonzero within the last 8 DATA terms (parser/context problem or formula/DATA conflict).
  resid_ok(gen artifact) -- [anum, text]: one-step residual is 0 everywhere (artifact of propagating b).
For recurrences the residual is sum_i q_i a(n-i) with q the integer char poly from parse_claim;
for g.f. claims it is the coefficient comparison."""
from __future__ import annotations

import argparse
import collections
import glob
import json
import re
import sqlite3

from discovery.arrays.avoid3 import parse_claim, seq_data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True)
    g = ap.parse_args()
    c = sqlite3.connect(glob.glob("data/oeis/index/*.sqlite")[0])
    H = []
    for f in g.inputs:
        H += json.load(open(f))["hits"]
    cat = collections.defaultdict(list)
    for h in H:
        a = h["anum"]
        off = int(str(c.execute("select offset from seq where anum=?", (a,)).fetchone()[0]).split(",")[0])
        A = {off + i: x for i, x in enumerate(seq_data(a))}
        N = max(A)
        cl = parse_claim(h["text"])
        if cl.kind == "gf":
            b = cl.gen(A, N)
            Z = [n for n in A if b.get(n) != A[n]]
        else:
            d = len(cl.q) - 1
            Z = [n for n in range(off + d, N + 1) if sum(q * A[n - i] for i, q in enumerate(cl.q)) != 0]
        m = re.search(r"for n\s*(>=|>)\s*(\d+)", h["text"])
        stated = (int(m.group(2)) + (m.group(1) == ">")) if m else None
        if not Z:
            cat["resid_ok(gen artifact)"].append((a, h["text"][:70]))
        elif N - max(Z) >= 8:
            cat["range"].append((a, stated, max(Z) + 1, N, len(Z), h["text"][:70]))
        else:
            cat["fail_late"].append((a, stated, Z[:6], N, h["text"][:70]))
    json.dump(cat, open(g.out, "w"))
    print({k: len(v) for k, v in cat.items()})


if __name__ == "__main__":
    main()
