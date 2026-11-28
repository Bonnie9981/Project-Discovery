"""Certified counts on cyclic strips: prisms C_n x P_2 and Moebius ladders.

For n >= n0 the sets S to count are cyclic words x_0..x_{n-1} of columns
(w bits each) such that every cyclic translate of the interior templates of
the ladder (strip.setup) is hit. With states = K-1 consecutive columns and
T[s, s'] = 1 when s, s' overlap and the K-column window hits every template
anchored at its last column, the count is trace(T^n) (prism) or
trace(R T^n) (Moebius; R swaps the two rows of every column, R T = T R).

Rigour: T is a D x D 0/1 matrix, so (Cayley-Hamilton) a(n) = trace(X T^n)
satisfies a linear recurrence of order <= D for all n >= 0. A sequence with a
recurrence of order <= D is determined by 2D terms, and Berlekamp-Massey on
the first 2D terms returns its minimal recurrence, valid for all n. The terms
are computed exactly: mod many primes with numpy, then CRT, using the bound
0 <= a(n) <= D * (2^w)^n.
"""
from __future__ import annotations

import numpy as np

from discovery.newseq.strip import Strip
from discovery.newseq.transfer import berlekamp_massey


def primes_below(lim):
    p = lim - 1
    while True:
        if p % 2 and all(p % q for q in range(3, int(p ** 0.5) + 1, 2)):
            yield p
        p -= 1


class Cyclic:
    def __init__(self, prop, family="ladder"):
        S = Strip(family, prop)
        self.w, self.K, self.tmpl = S.w, S.K, S.tmpl
        w, K = self.w, self.K
        self.D = 1 << (w * (K - 1))
        # window bits: column j of the window (0 = oldest .. K-1 = newest) at bits j*w..
        ok = []
        for win in range(1 << (w * K)):
            good = True
            for m in self.tmpl:
                # offset o = dc*w + r, dc <= 0 relative to the newest column K-1
                if not any((win >> ((K - 1 + (o // w)) * w + o % w)) & 1 for o in m):
                    good = False
                    break
            ok.append(good)
        T = np.zeros((self.D, self.D), dtype=np.int64)
        for win in range(1 << (w * K)):
            if ok[win]:
                s = win & (self.D - 1)          # columns 0..K-2
                t = win >> w                    # columns 1..K-1
                T[s, t] = 1
        self.T = T
        # row swap of every column (w = 2 only)
        R = np.zeros_like(T)
        for s in range(self.D):
            r = 0
            for j in range(K - 1):
                c = (s >> (j * w)) & 3
                r |= (((c & 1) << 1) | (c >> 1)) << (j * w)
            R[s, r] = 1
        self.R = R
        # the Moebius count trace(R T^n) needs the template list to be invariant under the row swap
        swapped = {tuple(sorted((o // w) * w + (1 - o % w) for o in m)) for m in self.tmpl}
        assert swapped == set(self.tmpl), "templates not symmetric under the row swap"
        assert (R @ T == T @ R).all()

    def traces(self, N, twist=False):
        """Exact a(n) = trace(X T^n), n = 0..N-1, X = I or R."""
        D, base = self.D, 1 << self.w
        bound = D * base ** N
        ps, prod = [], 1
        cand = primes_below(1 << 25)
        while prod <= 2 * bound:
            p = next(cand)
            ps.append(p)
            prod *= p
        res = []
        for p in ps:
            Tp = self.T % p
            P = (self.R if twist else np.eye(D, dtype=np.int64)) % p
            seq = []
            for _ in range(N):
                seq.append(int(np.trace(P) % p))
                P = (P @ Tp) % p
            res.append(seq)
        out = []
        for n in range(N):
            x, m = 0, 1
            for p, seq in zip(ps, res):
                # CRT step
                t = ((seq[n] - x) * pow(m, -1, p)) % p
                x, m = x + m * t, m * p
            out.append(x)
        return out


def certify(prop, twist=False, family="ladder"):
    C = Cyclic(prop, family)
    seq = C.traces(2 * C.D + 2, twist)
    coef = berlekamp_massey(seq)
    assert 2 * len(coef) <= 2 * C.D
    # sanity: the recurrence reproduces all computed terms
    r = len(coef)
    for n in range(r, len(seq)):
        assert seq[n] == sum(coef[i] * seq[n - 1 - i] for i in range(r))
    return [int(c) if c.denominator == 1 else c for c in coef], seq, C


def prism(n):
    """C_n x P_2, vertex 2c + r."""
    return {2 * c + r: {2 * c + 1 - r} | {2 * ((c + d) % n) + r for d in (-1, 1)}
            for c in range(n) for r in range(2)}


def moebius(n):
    """Moebius ladder on 2n vertices: the ladder P_2 x P_n plus edges (n-1, r) - (0, 1-r)."""
    g = {2 * c + r: {2 * c + 1 - r} | {2 * d + r for d in (c - 1, c + 1) if 0 <= d < n}
         for c in range(n) for r in range(2)}
    for r in range(2):
        g[2 * (n - 1) + r].add(1 - r)
        g[1 - r].add(2 * (n - 1) + r)
    return g


def translates(tmpl, n, twist):
    """Template offsets (dc*2 + r, dc <= 0) anchored at every column c, read cyclically."""
    out = set()
    for c in range(n):
        for m in tmpl:
            vs = set()
            for o in m:
                dc, r = o // 2, o % 2
                cc = c + dc
                if cc < 0:
                    cc += n
                    if twist:
                        r = 1 - r
                vs.add(2 * cc + r)
            out.add(frozenset(vs))
    return out


def masks_match(prop, n, twist):
    """True if 'S meets every needed set' on the n-prism (Moebius ladder) is the same
    condition as 'S meets every cyclic translate of the templates'."""
    from discovery.newseq.transfer import masks_for
    C = Strip("ladder", prop)
    g = moebius(n) if twist else prism(n)
    A = set(map(frozenset, masks_for(g, prop)))
    B = translates(C.tmpl, n, twist)
    # same up-closure: every set of each list contains a set of the other list
    return all(any(b <= a for b in B) for a in A) and all(any(a <= b for a in A) for b in B)
