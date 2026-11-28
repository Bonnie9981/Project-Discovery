"""Critic 獨立重算（DISC-0033）。不 import 專案任何模組，只讀 gf.json 和 b-file 當作比對資料。

做法（全部直接用定義，不用「mask 清單」）：
  LD：S 支配，且任兩個不在 S 的點 u != v 有 N(u)∩S != N(v)∩S。
  ID：每個 N[v]∩S 非空，且兩兩不同。
1. 暴力：所有子集合，所有點對（不只距離 <= 2）。稜柱、Möbius n = 3..9，3×n n = 1..6。
2. 稜柱／Möbius：每個位置各自從實際圖建 256×256 轉移矩陣（不假設平移不變、不用 R），
   count = trace(T_0 ... T_{n-1})，對幾個 < 2^20 的質數算再 CRT。n = 7..60。
3. 3×n：路徑的欄 DP，每一欄的條件從實際圖 P_3×P_n 直接由定義算，大整數（object 陣列），
   n = 1..NMAX。
然後和 gf.json 的 P/Q 展開、b-file 比。
用法：python records/DISC-0033/critic_check.py [NMAX_grid]
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


# ---------- graphs (own construction) ----------
def prism_g(n):
    adj = {}
    for c in range(n):
        for r in range(2):
            adj[(c, r)] = {(c, 1 - r), ((c + 1) % n, r), ((c - 1) % n, r)}
    return adj


def moebius_g(n):
    # vertices 0..2n-1 on a cycle, v ~ v+1 and v ~ v+n; column c = {c, c+n}
    # map to (column, row): vertex c -> (c, 0), vertex c+n -> (c, 1)
    N = 2 * n
    lab = lambda v: (v % n, v // n)
    adj = {lab(v): set() for v in range(N)}
    for v in range(N):
        for u in ((v + 1) % N, (v - 1) % N, (v + n) % N):
            adj[lab(v)].add(lab(u))
    return adj


def grid_g(n):
    adj = {}
    for c in range(n):
        for r in range(3):
            adj[(c, r)] = {(c + dc, r + dr) for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
                           if 0 <= c + dc < n and 0 <= r + dr < 3}
    return adj


# ---------- brute force by definition ----------
def brute(adj, prop):
    V = sorted(adj)
    idx = {v: i for i, v in enumerate(V)}
    N = len(V)
    total = 0
    CH = 1 << 16
    for start in range(0, 1 << N, CH):
        S = np.arange(start, min(start + CH, 1 << N), dtype=np.int64)
        insS = [(S >> i) & 1 for i in range(N)]
        opn = []
        cl = []
        for v in V:
            o = np.zeros_like(S)
            for u in adj[v]:
                o |= S & (1 << idx[u])
            opn.append(o)
            cl.append(o | (S & (1 << idx[v])))
        ok = np.ones(len(S), bool)
        for i in range(N):
            ok &= cl[i] != 0
        for i, j in itertools.combinations(range(N), 2):
            if prop == "ID":
                ok &= cl[i] != cl[j]
            else:
                ok &= (insS[i] == 1) | (insS[j] == 1) | (opn[i] != opn[j])
        total += int(ok.sum())
    return total


# ---------- local conditions, evaluated on a window ----------
def conditions(adj, prop, dist2_only=True):
    """List of (vertices involved, predicate builder). Each condition is
    'vertex v dominated' or 'pair u,v separated'. For pairs at distance >= 3 the
    condition follows from domination (closed neighbourhoods disjoint)."""
    V = sorted(adj)
    conds = []
    for v in V:
        conds.append(("dom", v, None))
    ball2 = {u: set().union(*(adj[x] | {x} for x in adj[u] | {u})) for u in V}
    for u in V:
        for v in sorted(ball2[u]):
            if u < v:
                conds.append(("sep", u, v))
    return conds


def deps(adj, cond):
    _, u, v = cond
    d = set(adj[u]) | {u}
    if v is not None:
        d |= set(adj[v]) | {v}
    return d


def eval_cond(adj, prop, cond, bit):
    """bit(x) -> boolean numpy array (x in S)."""
    kind, u, v = cond
    if kind == "dom":
        out = None
        for x in set(adj[u]) | {u}:
            out = bit(x) if out is None else out | bit(x)
        return out
    if prop == "ID":
        Nu, Nv = set(adj[u]) | {u}, set(adj[v]) | {v}
    else:
        Nu, Nv = set(adj[u]), set(adj[v])
    out = None
    for x in Nu ^ Nv:
        out = bit(x) if out is None else out | bit(x)
    if out is None:
        out = np.zeros_like(bit(u))
    if prop == "LD":
        out = out | bit(u) | bit(v)
    return out


# ---------- cyclic: per-position matrices, trace mod primes ----------
def primes_below(lim, k):
    out, p = [], lim - 1
    while len(out) < k:
        if p % 2 and all(p % q for q in range(3, int(p ** 0.5) + 1, 2)):
            out.append(p)
        p -= 2 if p % 2 else 1
    return out


def cyclic_count(adj, n, prop, primes):
    # window = columns j-4..j (5 columns x 2 bits); bit position of (j-k, r) = 2k + r
    conds = conditions(adj, prop)
    W = np.arange(1 << 10, dtype=np.int64)
    at = {j: [] for j in range(n)}
    for cd in conds:
        cols = {c for c, _ in deps(adj, cd)}
        # smallest cyclic interval containing cols; its end column
        best = None
        for e in range(n):
            ln = max((e - c) % n for c in cols)
            if best is None or ln < best[0]:
                best = (ln, e)
        assert best[0] <= 4, "condition wider than 5 columns"
        at[best[1]].append(cd)
    mats = []
    for j in range(n):
        ok = np.ones(1 << 10, bool)
        def bit(x, j=j):
            c, r = x
            k = (j - c) % n
            assert k <= 4
            return ((W >> (2 * k + r)) & 1).astype(bool)
        for cd in at[j]:
            ok &= eval_cond(adj, prop, cd, bit)
        T = np.zeros((256, 256), dtype=np.int64)
        # state before = columns j-4..j-1 -> bits of window >> 2 ; state after = columns j-3..j -> window & 255
        for w in np.nonzero(ok)[0]:
            T[w >> 2, w & 255] = 1
        mats.append(T)
    # float64 BLAS is exact here: entries < p < 2^20, row sums of products < 256 * 2^40 < 2^53
    res = []
    for p in primes:
        M = np.eye(256)
        for T in mats:
            M = np.fmod(M @ T.astype(float), p)
        res.append(int(round(np.trace(M))) % p)
    x, m = 0, 1
    for r, p in zip(res, primes):
        x, m = x + m * (((r - x) * pow(m, -1, p)) % p), m * p
    assert x < m // 2
    return x


# ---------- 3 x n grid: exact path DP ----------
def grid_counts(nmax, prop):
    out = {}
    W = np.arange(1 << 15, dtype=np.int64)
    for n in range(1, nmax + 1):
        adj = grid_g(n)
        conds = conditions(adj, prop)
        at = {j: [] for j in range(n)}
        for cd in conds:
            cols = {c for c, _ in deps(adj, cd)}
            assert max(cols) - min(cols) <= 4
            at[max(cols)].append(cd)
        V = np.zeros(1 << 12, dtype=object)
        V[0] = 1
        for j in range(n):
            def bit(x, j=j):
                c, r = x
                return ((W >> (3 * (j - c) + r)) & 1).astype(bool)
            ok = np.ones(1 << 15, bool)
            for cd in at[j]:
                ok &= eval_cond(adj, prop, cd, bit)
            Wv = V[(W >> 3) & 4095] * ok        # window: old state shifted, new column in low bits
            # new state = window & 4095: window = (oldest col << 12) | rest
            V = Wv.reshape(8, 4096).sum(axis=0)
        out[n] = int(V.sum())
    return out


def series(P, Q, N):
    a = []
    for i in range(N):
        v = P[i] if i < len(P) else 0
        v -= sum(Q[j] * a[i - j] for j in range(1, min(i, len(Q) - 1) + 1))
        a.append(v)
    return a


def main():
    nmax_grid = int(sys.argv[1]) if len(sys.argv) > 1 else 80
    GF = json.loads((ROOT / "results/prism-locating/code/gf.json").read_text())
    bad = 0
    primes = primes_below(1 << 20, 8)   # product ~ 2^160 > 2 * 256 * 4^60
    names = {"LD": "locating_dominating", "ID": "identifying_code"}
    for fam, f in (("prism", prism_g), ("moebius", moebius_g)):
        for tag, prop in names.items():
            a = series(GF[f"{fam}_{prop}"]["P"], GF[f"{fam}_{prop}"]["Q"], 61)
            br = {n: brute(f(n), tag) for n in range(3, 10)}
            tr = {n: cyclic_count(f(n), n, tag, primes) for n in range(7, 61)}
            ok1 = all(br[n] == a[n] for n in br)
            ok2 = all(tr[n] == a[n] for n in tr)
            ok3 = all(br[n] == tr[n] for n in (7, 8, 9))
            print(f"{fam} {tag}: brute n=3..9 {ok1} {[br[n] for n in range(3, 8)]}; "
                  f"own trace n=7..60 {ok2}; overlap {ok3}")
            bad += not (ok1 and ok2 and ok3)
    for tag, prop in names.items():
        a = series(GF[f"grid3_{prop}"]["P"], GF[f"grid3_{prop}"]["Q"], nmax_grid + 1)
        br = {n: brute(grid_g(n), tag) for n in range(1, 7)}
        dp = grid_counts(nmax_grid, tag)
        ok1 = all(br[n] == a[n] == dp[n] for n in br)
        ok2 = all(dp[n] == a[n] for n in dp)
        print(f"3xn {tag}: brute n=1..6 {ok1} {[br[n] for n in br]}; own DP n=1..{nmax_grid} {ok2}")
        bad += not (ok1 and ok2)
    print("ALL OK" if not bad else f"{bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
