"""CRITIC COPY of datascan.py with DATA read from raw .seq files (sqlite has no S/T/U lines).
Scan every OEIS entry: does an Empirical/conjectured recurrence, polynomial or g.f.
contradict the entry's own DATA (%S/%T/%U)? python -m discovery.arrays.datascan --out f.json"""
from __future__ import annotations

import argparse
import glob
import json
import os
import signal
import sqlite3

from discovery.arrays.avoid3 import parse_claim
from discovery.arrays.check import claim_lines


class TO(Exception):
    pass


def _alarm(*_):
    raise TO()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", default="A000000")
    ap.add_argument("--end", default="A999999")
    ap.add_argument("--bfiles", action="store_true")
    g = ap.parse_args()
    c = sqlite3.connect(glob.glob("data/oeis/index/*.sqlite")[0])
    anums = [a for (a,) in c.execute(
        "select distinct anum from line where tag='F' and (text like 'Empirical%' or text like 'Conjecture%') and anum between ? and ? order by anum",
        (g.start, g.end))]
    signal.signal(signal.SIGALRM, _alarm)
    out, stats = [], {"entries": len(anums), "claims": 0, "parsed": 0, "contradict": 0, "empty_data_entries": 0}
    for a in anums:
        off = c.execute("select offset from seq where anum=?", (a,)).fetchone()[0]
        off = int(str(off).split(",")[0])
        _p = f"data/oeis/oeisdata/seq/{a[:4]}/{a}.seq"
        S = "".join(l.split(None, 2)[2].strip() for l in open(_p).read().splitlines() if l[:2] in ("%S", "%T", "%U"))
        try:
            data = [int(x) for x in S.replace(" ", "").split(",") if x]
        except ValueError:
            continue
        stats["empty_data_entries"] += (not data)
        A = {off + i: x for i, x in enumerate(data)}
        bf = f"data/oeis/bfiles/b{a[1:]}.txt"
        if g.bfiles and os.path.exists(bf):
            B = {}
            for ln in open(bf, errors="replace"):
                p_ = ln.split("#")[0].split()
                if len(p_) >= 2:
                    try:
                        B[int(p_[0])] = int(p_[1])
                    except ValueError:
                        pass
            if B and all(B.get(k) == v for k, v in A.items()):
                A = B
        F = [t for (t,) in c.execute("select text from line where anum=? and tag='F' order by rowid", (a,))]
        for t in claim_lines(F):
            stats["claims"] += 1
            signal.alarm(2)
            try:
                cl = parse_claim(t)
                if cl is None:
                    continue
                stats["parsed"] += 1
                N = max(A)
                b = cl.gen(A, N)
                bad = [n for n in range(off, N + 1) if b.get(n) is not None and n in A and b[n] != A[n]]
            except TO:
                continue
            except Exception:
                continue
            finally:
                signal.alarm(0)
            if bad:
                stats["contradict"] += 1
                out.append({"anum": a, "text": t, "n": bad[0], "data": str(A[bad[0]]), "formula": str(b[bad[0]]), "nbad": len(bad), "N": N, "src": "bfile" if len(A) > len(data) else "data"})
    json.dump({"stats": stats, "hits": out}, open(g.out, "w"), indent=1)
    print(stats)


if __name__ == "__main__":
    main()
