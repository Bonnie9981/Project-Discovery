"""Checks for DISC-0033: locating-dominating sets and identifying codes of
prisms C_n x P_2, Moebius ladders and 3 x n grids.

  python results/prism-locating/code/check_batch3.py          (about 25 seconds)
  python results/prism-locating/code/check_batch3.py --part K (K = 1..4: re-run part of the certificates)

Each run stays under the project's 600-second limit: --part 1 = prism LD, --part 2 = Moebius LD
(about 5 minutes each), --part 3 = prism ID, Moebius ID and 3 x n ID, --part 4 = 3 x n LD.
--full runs all four parts in one process (about 11 minutes; over the limit, so prefer the parts).

The generating functions are read from gf.json next to this file.
  1. brute force over all subsets (numpy): prisms and Moebius ladders n = 3..10, 3 x n grids n = 1..6;
  2. prisms / Moebius: exact trace(T^n) (Python integers, no primes) for n <= 40
     equals the g.f. for n >= n0, and the needed sets equal the cyclic translates for 4 <= n <= 30;
  3. 3 x n grids: plain column DP with the actual sets of each graph (fast_strip.direct_counts) n <= 24;
  4. --part K / --full: rerun cyclic.certify and fast_strip.certify, compare the recurrences, and compare
     the certified 3 x n counts (n = 15..184) with the g.f.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from discovery.newseq.cyclic import Cyclic, masks_match, moebius, prism  # noqa: E402
from discovery.newseq.strip import grid3  # noqa: E402
from discovery.newseq.transfer import masks_for  # noqa: E402

GF = json.loads((Path(__file__).with_name("gf.json")).read_text())
PROPS = {"locating_dominating": "LD", "identifying_code": "ID"}


def series(P, Q, N):
    a = []
    for i in range(N):
        v = P[i] if i < len(P) else 0
        v -= sum(Q[j] * a[i - j] for j in range(1, min(i, len(Q) - 1) + 1))
        a.append(v)
    return a


def brute(g, prop):
    M, n = masks_for(g, prop), len(g)
    if M is None:
        return 0
    S, ok = np.arange(1 << n, dtype=np.int64), np.ones(1 << n, bool)
    for m in M:
        ok &= (S & sum(1 << x for x in m)) != 0
    return int(ok.sum())


def exact_trace(C, n, twist):
    D = len(C.T)
    X = [[int(C.R[i][j]) if twist else int(i == j) for j in range(D)] for i in range(D)]
    nz = [[j for j in range(D) if C.T[i][j]] for i in range(D)]
    out = []
    for _ in range(n + 1):
        out.append(sum(X[i][i] for i in range(D)))
        X = _mul(X, nz, D)
    return out


def _mul(X, nz, D):
    Y = [[0] * D for _ in range(D)]
    for i in range(D):
        Xi, Yi = X[i], Y[i]
        for k in range(D):
            if Xi[k]:
                for j in nz[k]:
                    Yi[j] += Xi[k]
    return Y


def main(full=False, part=None):
    parts = {1, 2, 3, 4} if full else ({part} if part else set())
    bad = 0
    for fam, f, tw in (("prism", prism, False), ("moebius", moebius, True)):
        for prop, tag in PROPS.items():
            g = GF[f"{fam}_{prop}"]
            a = series(g["P"], g["Q"], 45)
            br = [brute(f(n), prop) for n in range(3, 11)]
            ok1 = br == a[3:11]
            C = Cyclic(prop)
            tr = exact_trace(C, 40, tw)
            n0 = 5 if (fam, prop) == ("prism", "locating_dominating") else 4
            ok2 = tr[n0:41] == a[n0:41]
            ok3 = all(masks_match(prop, n, tw) for n in range(n0, 31))
            print(f"{fam} {tag}: brute n<=10 {ok1}, exact trace n={n0}..40 {ok2}, sets = translates n={n0}..30 {ok3}")
            bad += not (ok1 and ok2 and ok3)
    from discovery.newseq.fast_strip import direct_counts
    for prop, tag in PROPS.items():
        g = GF[f"grid3_{prop}"]
        a = series(g["P"], g["Q"], 30)
        br = [brute(grid3(n), prop) for n in range(1, 7)]
        dc = direct_counts("grid3", prop, range(1, 25))
        ok1 = br == a[1:7]
        ok2 = [dc[n] for n in range(1, 25)] == a[1:25]
        print(f"3 x n {tag}: brute n<=6 {ok1}, column DP n<=24 {ok2}")
        bad += not (ok1 and ok2)
    if parts:
        from discovery.newseq import cyclic, fast_strip
        for fam, tw in (("prism", False), ("moebius", True)):
            for prop, tag in PROPS.items():
                want = (1 if fam == "prism" else 2) if tag == "LD" else 3
                if want not in parts:
                    continue
                coef = cyclic.certify(prop, tw)[0]
                Q = [1] + [-c for c in coef]
                while Q[-1] == 0:
                    Q.pop()
                ok = Q == GF[f"{fam}_{prop}"]["Q"]
                print(f"certificate {fam} {tag}: {ok}")
                bad += not ok
        for prop, tag in PROPS.items():
            if (4 if tag == "LD" else 3) not in parts:
                continue
            coef, nfrom, counts, _ = fast_strip.certify("grid3", prop, nterms=170)
            g = GF[f"grid3_{prop}"]
            a = series(g["P"], g["Q"], 185)
            ok = ([1] + [-c for c in coef] == g["Q"] and nfrom == g["nfrom"]
                  and all(counts[n] == a[n] for n in counts))
            print(f"certificate 3 x n {tag}: {ok} (recurrence proved for n >= {nfrom})")
            bad += not ok
    print("ALL OK" if not bad else f"{bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    part = int(sys.argv[sys.argv.index("--part") + 1]) if "--part" in sys.argv else None
    sys.exit(main("--full" in sys.argv, part))
