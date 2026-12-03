"""Run avoid3 over the OEIS family: python -m discovery.arrays.check [--only A......] [--out file]."""
from __future__ import annotations

import argparse
import glob
import json
import sqlite3
import time

from discovery.arrays.avoid3 import seq_data, Avoid3, parse_claim, parse_name


def claim_lines(F):
    out, inblock = [], False
    for t in F:
        if t.startswith("Conjecture") and "(Start)" in t:
            inblock = True
            continue
        if inblock:
            if t.startswith("(End)"):
                inblock = False
                continue
            out.append(t)
        elif t.startswith("Empirical") or t.startswith("Conjecture"):
            out.append(t)
    return out


def check_entry(c, anum, nmax=60, log=print):
    name, offset = c.execute("select name, offset from seq where anum=?", (anum,)).fetchone()
    pr = parse_name(name)
    if not pr:
        return None
    w, H, V = pr
    data = seq_data(anum)
    off = int(str(offset).split(",")[0])
    F = [t for (t,) in c.execute("select text from line where anum=? and tag='F' order by rowid", (anum,))]
    A = Avoid3(w, H, V)
    a = A.exact_terms(nmax)
    res = {"anum": anum, "width": w, "states": len(A.states), "claims": []}
    # model check against DATA
    mism = [off + i for i, x in enumerate(data) if off + i <= nmax and ({0: 1, **a})[off + i] != x]
    res["data_ok"] = not mism
    res["data_mismatch"] = mism[:5]
    if mism:
        return res
    for t in claim_lines(F):
        cl = parse_claim(t)
        r = {"text": t}
        if cl is None:
            r["status"] = "unparsed"
            res["claims"].append(r)
            continue
        b = cl.gen(a, nmax)
        bad = [n for n in range(max(off, 1), nmax + 1) if b.get(n) is not None and b[n] != a[n]]
        if bad:
            n = bad[0]
            r.update(status="REFUTED", n=n, a=str(a[n]), b=str(b[n]), in_data=(n - off) < len(data))
            res["claims"].append(r)
            continue
        d = len(cl.q) - 1
        n_at = max(cl.rec_from, d + 2)
        if n_at > nmax:
            r["status"] = "too_long"
            res["claims"].append(r)
            continue
        ok = False
        for nn in range(n_at, min(n_at + 12, nmax) + 1):
            if A.certify(cl.q, nn, "row") or A.certify(cl.q, nn, "col"):
                ok, n_at = True, nn
                break
        status = "PROVED" if ok else "numeric_only"
        if not ok:
            # Cayley-Hamilton fallback: a satisfies the char poly of M (degree S) for n >= S+2,
            # b satisfies q for n >= rec_from, so e = a - b satisfies an order S+d recurrence
            # from n0 on; zero on [off, need] forces e == 0.
            S_ = len(A.states)
            need = max(2 + S_, cl.rec_from) + S_ + d
            if need <= nmax:
                status, n_at = "PROVED_CH", need
        r.update(status=status, order=d, n_at=n_at)
        res["claims"].append(r)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--maxwidth", type=int, default=6)
    ap.add_argument("--nmax", type=int, default=60)
    ap.add_argument("--out", default="")
    g = ap.parse_args()
    c = sqlite3.connect(glob.glob("data/oeis/index/*.sqlite")[0])
    if g.only:
        anums = g.only
    else:
        anums = [a for a, n in c.execute("select anum,name from seq where name like '%arrays avoiding%horizontally%vertically%' order by anum")
                 if parse_name(n) and parse_name(n)[0] <= g.maxwidth]
    out = []
    for a in anums:
        t0 = time.time()
        r = check_entry(c, a, g.nmax)
        if r is None:
            continue
        r["sec"] = round(time.time() - t0, 1)
        out.append(r)
        st = [x["status"] for x in r["claims"]]
        print(a, "w", r["width"], "data_ok", r["data_ok"], st, r["sec"], flush=True)
    if g.out:
        json.dump(out, open(g.out, "w"), indent=1)


if __name__ == "__main__":
    main()
