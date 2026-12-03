"""Critic: re-evaluate every PROVED claim text with an independent evaluator vs real DATA; probe parse_claim."""
import json, re, glob, sqlite3
from fractions import Fraction
import sympy as sp
db = sqlite3.connect(glob.glob("data/oeis/index/*.sqlite")[0])
def data_of(a):
    txt = open(f"data/oeis/oeisdata/seq/{a[:4]}/{a}.seq").read()
    S = "".join(l.split(None, 2)[2].strip() for l in txt.splitlines() if l[:2] in ("%S", "%T", "%U"))
    off = int(db.execute("select offset from seq where anum=?", (a,)).fetchone()[0])
    return {off + i: int(x) for i, x in enumerate(S.split(",") if S else [])}
x = sp.symbols("x")
def indep(text, A):
    """return (kind, n_checked, n_bad, firstbad) or None"""
    t = re.sub(r"\s*-\s*_.*$", "", text).strip().rstrip(".")
    isgf = "g.f." in t.lower().split(":")[0] or t.lower().startswith("g.f.")
    t = re.sub(r"^(Empirical|Conjecture)[^:]*:\s*", "", t)
    t = t.replace("^", "**")
    if isgf:
        if t.lower().startswith("g.f."): t = t.split(":", 1)[1]
        t = "g.f.:" + t
        e = sp.sympify(t.split(":", 1)[1].replace("**", "**"), locals={"x": x})
        N = max(A) + 1
        num, den = sp.fraction(sp.together(e))
        nc = sp.Poly(sp.expand(num), x).all_coeffs()[::-1]; dc = sp.Poly(sp.expand(den), x).all_coeffs()[::-1]
        s_ = []
        for k in range(N + 1):
            v = sp.Rational(nc[k]) if k < len(nc) else sp.Integer(0)
            for i in range(1, min(k, len(dc) - 1) + 1): v -= dc[i] * s_[k - i]
            s_.append(v / dc[0])
        co = lambda k: s_[k]
        bad = [n for n in A if n >= 0 and co(n) != A[n]]
        return "gf", len(A), len(bad), bad[:1]
    m = re.match(r"a\(n\)\s*=\s*(.*?)(?:\s+for\s+n\s*(>=|>)\s*(\d+))?$", t)
    lo = (int(m.group(3)) + (m.group(2) == ">")) if m.group(3) else None
    rhs = m.group(1)
    res = 0; bad = []
    for n in sorted(A):
        if lo is not None and n < lo: continue
        env = {"n": n}
        ok = True
        def aa(k):
            return A[k]
        try:
            v = eval(re.sub(r"a\(n-(\d+)\)", r"aa(n-\1)", rhs.replace("**", "**")), {"aa": lambda k: A[k], "n": n, "Fraction": Fraction}) if "a(" in rhs else None
            if v is None:
                v = sp.sympify(rhs, locals={"n": n})
        except KeyError:
            continue
        res += 1
        if sp.Rational(v) != A[n]: bad.append(n)
    return "rec/poly", res, len(bad), bad[:1]
if __name__ == "__main__":
    tot = nbad = 0; none = 0; short = 0
    for f in ["check_w2-5", "check_w6-7"]:
        for e in json.load(open(f"records/DISC-0034/{f}.json")):
            A = data_of(e["anum"])
            for c in e["claims"]:
                if not c["status"].startswith("PROVED"): continue
                try: r = indep(c["text"], A)
                except Exception as ex: none += 1; print("EVALFAIL", e["anum"], c["text"][:90], type(ex).__name__); continue
                tot += 1
                if r[2]: nbad += 1; print("BAD", e["anum"], c["text"][:100], r)
                if r[1] < 5: short += 1
    print("claims independently checked", tot, "bad", nbad, "evalfail", none, "with<5 terms compared", short)
