"""Fast modular version of strip.py (same argument, numpy + CRT).

State = bits of the last K columns (nb = w*K bits), V_t[s] = number of partial
sets. Whether a mask is hit depends only on the new state s2, so every step is
"sum out the oldest column, append the new one, zero the states that miss a
mask". Everything is done mod several primes p < 2^31 (entries stay < 2^62);
exact integers come back by CRT with the a-priori bound 0 <= V_t[s] <= 2^(w(t+1)).

certify() checks the vector identity V_{k+r} = sum c_i V_{k+r-1-i} at k = t0
modulo primes (< 2^31) whose product exceeds 2 (1 + sum|c_i|) 2^(w(k+r+1)), which
proves it over the integers; the rest is exactly the argument of strip.py.
"""
from __future__ import annotations

import numpy as np

from discovery.newseq.strip import Strip
from discovery.newseq.transfer import berlekamp_massey, local_masks as masks_for


def _primes(lim=1 << 31):
    p = lim - 1
    while True:
        if p % 2 and all(p % q for q in range(3, int(p ** 0.5) + 1, 2)):
            yield p
        p -= 1


class FastStrip(Strip):
    def __init__(self, family, prop):
        super().__init__(family, prop)
        self.idx = np.arange(1 << self.nb, dtype=np.int64)
        self._cache = {}

    def ok(self, rel):
        """Boolean array over new states s2: every mask in rel is hit."""
        key = tuple(sorted(tuple(sorted(m)) for m in rel))
        if key not in self._cache:
            w, ok = self.w, np.ones(1 << self.nb, dtype=bool)
            for m in key:
                hit = np.zeros(1 << self.nb, dtype=bool)
                for o in m:
                    hit |= ((self.idx >> ((-(o // w)) * w + o % w)) & 1).astype(bool)
                ok &= hit
            self._cache[key] = ok
        return self._cache[key]

    def step(self, V, rel, P):
        """V: (len(P), 2^nb) array of residues; P: column vector of primes."""
        w, nb = self.w, self.nb
        U = V.reshape(len(P), 1 << w, 1 << (nb - w)).sum(axis=1) % P   # drop oldest column
        out = np.zeros_like(V)
        for col in range(1 << w):
            out[:, col::1 << w] = U                                    # s2 = (low << w) | col
        return out * self.ok(rel)

    def _by_col(self, n):
        w, by = self.w, {}
        for m in masks_for(self.f(n), self.prop):
            by.setdefault(max(x // w for x in m), []).append(m)
        return by

    def _rel(self, by, t):
        w = self.w
        rel = [tuple((x // w - t) * w + x % w for x in m) for m in by.get(t, [])]
        assert all(-(o // w) < self.K for m in rel for o in m), "mask wider than the state"
        return rel

    def run(self, T, nmax, primes):
        """(V_t mod each prime for t < T, counts mod each prime for n <= nmax)."""
        P = np.array(primes, dtype=np.int64).reshape(-1, 1)
        by = self._by_col(T + self.hi + 2 * self.K + 5)
        V = np.zeros((len(primes), 1 << self.nb), dtype=np.int64)
        V[:, 0] = 1
        Vs = []
        for t in range(T):
            V = self.step(V, self._rel(by, t), P)
            Vs.append(V.astype(np.int32))
        counts = {}
        nmin = self.lo + self.hi + 2 * self.K
        for n in range(nmin, nmax + 1):
            byn = self._by_col(n)
            start = n - self.hi - self.K
            W = Vs[start - 1].astype(np.int64)
            for t in range(start, n):
                W = self.step(W, self._rel(byn, t), P)
            counts[n] = [int(x) for x in (W.sum(axis=1) % P[:, 0])]
        return Vs, counts


def crt(residues, primes):
    x, m = 0, 1
    for r, p in zip(residues, primes):
        x, m = x + m * (((r - x) * pow(m, -1, p)) % p), m * p
    return x


def certify(family, prop, nterms=160, t0=None):
    S = FastStrip(family, prop)
    t0 = t0 if t0 is not None else S.lo + S.K
    big = S.f(t0 + S.hi + 2 * S.K + 10)
    at_t0 = {tuple(sorted((x // S.w - t0) * S.w + x % S.w for x in m)) for m in masks_for(big, S.prop)
             if max(x // S.w for x in m) == t0}
    assert at_t0 == set(S.tmpl), "t0 is not yet in the interior"
    nmin = S.lo + S.hi + 2 * S.K
    nmax = nmin + nterms - 1
    T = nmax + 1
    bound = 2 * (1 << (S.w * (T + 1)))
    ps, prod = [], 1
    for p in _primes():
        ps.append(p)
        prod *= p
        if prod > bound:
            break
    Vs, cm = S.run(T, nmax, ps)
    counts = {n: crt(cm[n], ps) for n in range(nmin, nmax + 1)}
    seq = [counts[n] for n in range(nmin, nmax + 1)]
    coef = berlekamp_massey(seq)
    r = len(coef)
    assert 2 * r + 4 < len(seq), "not enough terms for this order"
    assert all(c.denominator == 1 for c in coef)
    coef = [int(c) for c in coef]
    k = t0
    need = 2 * (1 + sum(abs(c) for c in coef)) * (1 << (S.w * (k + r + 1)))
    assert prod > need
    P = np.array(ps, dtype=np.int64).reshape(-1, 1)
    rhs = np.zeros_like(Vs[0])
    for i, c in enumerate(coef):
        rhs = (rhs + (c % P) * Vs[k + r - 1 - i].astype(np.int64)) % P   # residues < 2^31, product < 2^62
    if not np.array_equal(Vs[k + r] % P, rhs):
        return None
    return coef, t0 + r + S.hi + S.K + 1, counts, S


def direct_counts(family, prop, ns):
    """Exact counts using the actual masks of each graph for every column (no
    interior/template assumption): the plain column DP, mod primes + CRT."""
    S = FastStrip(family, prop)
    out = {}
    for n in ns:
        ps, prod = [], 1
        for p in _primes():
            ps.append(p)
            prod *= p
            if prod > 2 * (1 << (S.w * n)):
                break
        P = np.array(ps, dtype=np.int64).reshape(-1, 1)
        by = S._by_col(n)
        V = np.zeros((len(ps), 1 << S.nb), dtype=np.int64)
        V[:, 0] = 1
        for t in range(n):
            V = S.step(V, S._rel(by, t), P)
        out[n] = crt([int(x) for x in V.sum(axis=1) % P[:, 0]], ps)
    return out
