"""Check R. H. Hardin's empirical formulas for 0..1 arrays avoiding 3-patterns.

OEIS has ~280 entries named
  "Number of n X k 0..1 arrays avoiding P1 and P2 horizontally and Q1 and Q2 vertically."
(or k X n), most with "Empirical:" recurrences / polynomials and Colin Barker's
"Empirical g.f." / "Conjectures from" blocks. For fixed width k the count is
a(n) = u M^(n-2) 1, where the state is the last two rows. A claimed formula is
turned into a claimed sequence b(n) together with a linear recurrence Q that b
satisfies for n > n_b. We then

  * PROVE the claim by a vector identity: Q(M) applied to the row vectors
    w_n = u M^(n-2) (or to the column vectors M^(n-2) 1) vanishes at one n, so the
    scalar recurrence holds for every later n; plus a(n) = b(n) on enough
    initial terms (exact, by CRT over primes);
  * or REFUTE it by an n with a(n) != b(n), a(n) computed exactly (CRT) and by
    brute force for small n.

All vector arithmetic is modulo primes p < 2^31; identities are certified with a
prime product exceeding twice the a-priori bound (1 + sum |c_i|) * 2^(k*n).
"""
from __future__ import annotations

import itertools
import re
from fractions import Fraction

import numpy as np
from scipy import sparse

NAME = re.compile(
    r"Number of (n|\d+) X (n|\d+) 0\.\.1 arrays avoiding (\d \d \d) and (\d \d \d) "
    r"horizontally and (\d \d \d) and (\d \d \d) vertically\.?$")


def primes(lim=1 << 31):
    p = lim - 1
    while True:
        if p % 2 and all(p % q for q in range(3, int(p ** 0.5) + 1, 2)):
            yield p
        p -= 1


PRIMES = list(itertools.islice(primes(), 400))


def parse_name(name):
    """-> (width, H, V) as an n X width problem (transposing k X n), or None."""
    m = NAME.match(name)
    if not m:
        return None
    r, c, h1, h2, v1, v2 = m.groups()
    H = [tuple(map(int, s.split())) for s in (h1, h2)]
    V = [tuple(map(int, s.split())) for s in (v1, v2)]
    if r == "n" and c != "n":
        return int(c), H, V
    if c == "n" and r != "n":
        return int(r), V, H  # transpose: rows become columns
    return None


def _hits(a, b, c, pat, full):
    m = full
    for x, p in zip((a, b, c), pat):
        m &= x if p else ~x
    return m & full


class Avoid3:
    def __init__(self, width, H, V):
        self.w, self.H, self.V = width, H, V
        full = (1 << width) - 1
        self.full = full
        rows = []
        for r in range(1 << width):
            # horizontal: bits j, j+1, j+2 of the row, leftmost = highest bit
            ok = all(not _hits(r >> 2, r >> 1, r, p, full >> 2) for p in H) if width >= 3 else True
            if ok:
                rows.append(r)
        self.rows = rows
        states = [(a, b) for a in rows for b in rows]
        idx = {s: i for i, s in enumerate(states)}
        self.states = states
        I, J = [], []
        for i, (a, b) in enumerate(states):
            for c in rows:
                if all(not _hits(a, b, c, p, full) for p in V):
                    I.append(i)
                    J.append(idx[(b, c)])
        n = len(states)
        self.M = sparse.csr_matrix((np.ones(len(I), dtype=np.int64), (I, J)), shape=(n, n))
        self.MT = self.M.T.tocsr()

    # a(n) = u M^(n-2) 1 for n >= 2 with u = all-ones over valid pairs
    def small(self, n):
        if n == 0:
            return 1
        if n == 1:
            return len(self.rows)
        return None

    def _row_vecs(self, upto, p):
        """w_n mod p for n = 2..upto (row vectors, as M^T applied)."""
        v = np.ones(len(self.states), dtype=np.int64)
        out = {2: v}
        for n in range(3, upto + 1):
            v = (self.MT @ v) % p
            out[n] = v
        return out

    def _col_vecs(self, upto, p):
        v = np.ones(len(self.states), dtype=np.int64)
        out = {2: v}
        for n in range(3, upto + 1):
            v = (self.M @ v) % p
            out[n] = v
        return out

    def terms_mod(self, upto, p):
        w = self._row_vecs(upto, p)
        t = {n: int(w[n].sum() % p) for n in w}
        t[1] = len(self.rows) % p
        return t

    def exact_terms(self, upto):
        """Exact a(1..upto) by CRT (bound 2^(w n))."""
        need = self.w * upto + 2
        ps, prod = [], 1
        for p in PRIMES:
            ps.append(p)
            prod *= p
            if prod.bit_length() > need:
                break
        res = {n: (0, 1) for n in range(1, upto + 1)}
        for p in ps:
            t = self.terms_mod(upto, p)
            for n in res:
                x, m = res[n]
                r = t[n]
                # CRT combine
                k = ((r - x) * pow(m, -1, p)) % p
                res[n] = (x + m * k, m * p)
        return {n: res[n][0] for n in res}

    def brute(self, n):
        cnt = 0
        for grid in itertools.product(self.rows, repeat=n):
            if all(not _hits(grid[i], grid[i + 1], grid[i + 2], p, self.full)
                   for i in range(n - 2) for p in self.V):
                cnt += 1
        return cnt

    def certify(self, coeffs, n_at, side="row"):
        """Check sum_i coeffs[i] * vec_{n_at - i} == 0 (coeffs[0] for vec_{n_at}) over Z.

        coeffs are integers. vec = row vectors (u M^(n-2)) or column vectors."""
        d = len(coeffs) - 1
        assert n_at - d >= 2
        bound = 2 * (1 + sum(abs(c) for c in coeffs)) * (1 << (self.w * n_at))
        prod = 1
        for p in PRIMES:
            vecs = (self._row_vecs if side == "row" else self._col_vecs)(n_at, p)
            acc = np.zeros(len(self.states), dtype=np.int64)
            for i, c in enumerate(coeffs):
                acc = (acc + (c % p) * vecs[n_at - i]) % p
            if acc.any():
                return False
            prod *= p
            if prod > bound:
                return True
        raise RuntimeError("ran out of primes")


# ---------- claims ----------

def poly_mul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


class Claim:
    """b(n) for n >= start, with integer recurrence coeffs q (q[0] b(n) + q[1] b(n-1) + ... = 0)
    valid for n >= rec_from. values(n) gives b(n) given the true a (for recurrence claims)."""

    def __init__(self, text, kind, q, rec_from, gen):
        self.text, self.kind, self.q, self.rec_from, self.gen = text, kind, q, rec_from, gen


def _num(s):
    s = s.strip().strip("()")
    return Fraction(s)


def parse_claim(text):
    try:
        return _parse_claim(text)
    except Exception:
        return None


def _parse_claim(text):
    """Return a Claim or None. Handles 'a(n) = sum c*a(n-i) [+ poly(n)] [for n>k]',
    'a(n) = poly(n)', and 'G.f.: N(x)/D(x)'."""
    import sympy as sp
    t = text.strip()
    t = re.sub(r"\s*-\s*_[^_]+_.*$", "", t)  # drop signature
    head = t.split(":")[0] if ":" in t else ""
    if re.search(r"\bfor\b|column|row|k\s*=|mod|even|odd|\(", head):
        return None
    t = re.sub(r"^(Empirical|Conjecture)\s*(?=g\.f\.)", "", t)
    t = re.sub(r"^(Empirical|Conjecture)[^:]*:\s*", "", t).strip()
    t = re.sub(r"\s*\(End\)\s*$", "", t)
    t = t.rstrip(". ")
    if re.search(r"mod|even|odd|floor|ceil|\[|binomial|A\d{6}|sqrt|\^n|\^\(n", t):
        return None
    m = re.match(r"(?:G\.f\.|g\.f\.)\s*:?\s*(.*)$", t)
    x, n = sp.symbols("x n")
    if m:
        expr = m.group(1).replace("^", "**")
        try:
            e = sp.sympify(expr, locals={"x": x})
        except Exception:
            return None
        num, den = sp.fraction(sp.together(e))
        num, den = sp.Poly(sp.expand(num), x), sp.Poly(sp.expand(den), x)
        if den.eval(0) == 0:
            return None
        dc = [int(c) for c in reversed(den.all_coeffs())]  # dc[i] coeff of x^i
        nc = [int(c) for c in reversed(num.all_coeffs())]
        d0 = dc[0]
        if abs(d0) != 1:
            return None

        def gen(a, N):
            s = [Fraction(0)] * (N + 1)
            for k in range(N + 1):
                acc = Fraction(nc[k] if k < len(nc) else 0)
                for i in range(1, min(k, len(dc) - 1) + 1):
                    acc -= dc[i] * s[k - i]
                s[k] = acc / d0
            return {k: s[k] for k in range(N + 1)}
        return Claim(text, "gf", dc, max(len(dc) - 1, len(nc)), gen)
    m = re.match(r"a\(n\)\s*=\s*(.*?)(?:\s*(?:for|,)\s*n\s*(>=|>)\s*(-?\d+))?\s*;?$", t)
    if not m:
        return None
    rhs, op, k = m.group(1), m.group(2), m.group(3)
    nfrom = (int(k) + (1 if op == ">" else 0)) if k else 1
    lags = sorted({int(g) for g in re.findall(r"a\(n-(\d+)\)", rhs)})
    syms = {L: sp.Symbol(f"A{L}") for L in lags}
    e = rhs
    for L in lags:
        e = e.replace(f"a(n-{L})", f"A{L}")
    if "a(" in e:
        return None
    try:
        ex = sp.expand(sp.sympify(e.replace("^", "**"), locals={**{str(s): s for s in syms.values()}, "n": n}))
    except Exception:
        return None
    coeffs = {}
    rest = ex
    for L, s in syms.items():
        c = ex.coeff(s)
        if c.free_symbols:
            return None
        coeffs[L] = Fraction(str(c))
        rest = rest - c * s
    rest = sp.expand(rest)
    if rest.free_symbols - {n}:
        return None
    pol = sp.Poly(rest, n)
    pc = [Fraction(str(c)) for c in reversed(pol.all_coeffs())]
    deg = pol.degree() if rest != 0 else -1
    d = max(lags) if lags else 0
    # homogeneous char poly 1 - sum c_L x^L, times (1-x)^(deg+1) for the polynomial part
    h = [Fraction(1)] + [Fraction(0)] * d
    for L, c in coeffs.items():
        h[L] -= c
    for _ in range(deg + 1):
        h = poly_mul(h, [1, -1])
    den = 1
    for c in h:
        den = den * c.denominator // np.gcd(den, c.denominator)
    q = [int(c * den) for c in h]

    def polyval(N):
        return sum(c * N ** i for i, c in enumerate(pc))

    def gen(a, N):
        b = {}
        for j in range(0, N + 1):
            if j < nfrom:
                b[j] = a.get(j)
            if j >= nfrom:
                if lags and any(j - L < 0 or b.get(j - L) is None for L in lags):
                    b[j] = a.get(j)
                    continue
                b[j] = sum(c * b[j - L] for L, c in coeffs.items()) + polyval(j)
        return b
    return Claim(text, "rec" if lags else "poly", q, nfrom + d + deg + 1, gen)


def seq_data(anum, root="data/oeis/oeisdata/seq"):
    """DATA (%S/%T/%U) from the raw .seq file (the sqlite index does not keep it)."""
    p = f"{root}/{anum[:4]}/{anum}.seq"
    s = ""
    try:
        for ln in open(p, encoding="utf-8", errors="replace"):
            if ln[:2] in ("%S", "%T", "%U"):
                s += ln.split(None, 2)[2].strip() if len(ln.split(None, 2)) > 2 else ""
    except FileNotFoundError:
        return []
    return [int(x) for x in s.replace(" ", "").split(",") if x]
