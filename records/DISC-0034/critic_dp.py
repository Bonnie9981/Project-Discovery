"""Critic: own pure-python DP (rows as tuples) for A207020 (n X 4) and A207347 (3 X n) far beyond DATA."""
import re, glob, sqlite3, itertools
from fractions import Fraction
db = sqlite3.connect(glob.glob("data/oeis/index/*.sqlite")[0])
def dp(w, H, V, N):
    rows = [r for r in itertools.product((0, 1), repeat=w) if not any(tuple(r[j:j+3]) == p for p in H for j in range(w - 2))]
    cur = {(a, b): 1 for a in rows for b in rows}; out = {1: len(rows), 2: len(cur)}
    for n in range(3, N + 1):
        nxt = {}
        for (a, b), c in cur.items():
            for r in rows:
                if all(tuple(x) not in V for x in zip(a, b, r)):
                    nxt[(b, r)] = nxt.get((b, r), 0) + c
        cur = nxt; out[n] = sum(cur.values())
    return out
def pats(a):
    nm = db.execute("select name from seq where anum=?", (a,)).fetchone()[0]
    m = re.match(r"Number of (\w+) X (\w+) .* avoiding (\d \d \d) and (\d \d \d) horizontally and (\d \d \d) and (\d \d \d) vertically", nm)
    f = lambda s: tuple(map(int, s.split()))
    return m.group(1), m.group(2), [f(m.group(3)), f(m.group(4))], [f(m.group(5)), f(m.group(6))]
a = dp(4, *pats("A207020")[2:], 80)
poly = lambda n: Fraction(6 * n**3) + Fraction(27, 2) * n**2 - Fraction(21, 2) * n
print("A207020 poly vs DP n<=80:", all(poly(n) == a[n] for n in a))
# 3 X n: transpose by hand: n rows' vertical patterns become horizontal over 3 columns -> swap roles
_, _, H, V = pats("A207347")
b = dp(3, V, H, 60)   # 3 X n array transposed is n X 3 with H<->V
terms = {}
txt = open("data/oeis/oeisdata/seq/A207/A207347.seq").read()
S = "".join(l.split(None, 2)[2].strip() for l in txt.splitlines() if l[:2] in ("%S", "%T", "%U")).split(",")
print("A207347 offset", db.execute("select offset from seq where anum='A207347'").fetchone()[0], "DATA", S[:6], "my DP n=1..6", [b[n] for n in range(1, 7)])
