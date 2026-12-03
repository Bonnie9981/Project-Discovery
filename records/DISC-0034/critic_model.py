"""Critic: re-do the 'model check vs DATA' with REAL data (raw .seq files), for all 215 family entries."""
import glob, json, sqlite3
from discovery.arrays.avoid3 import Avoid3, parse_name
db = sqlite3.connect(glob.glob("data/oeis/index/*.sqlite")[0])
pool = []
for f in ["check_w2-5", "check_w6-7"]:
    pool += [e["anum"] for e in json.load(open(f"records/DISC-0034/{f}.json"))]
bad, tot, nterm = [], 0, 0
for a in pool:
    name, off = db.execute("select name, offset from seq where anum=?", (a,)).fetchone()
    txt = open(f"data/oeis/oeisdata/seq/{a[:4]}/{a}.seq").read()
    S = "".join(l.split(None, 2)[2].strip() for l in txt.splitlines() if l[:2] in ("%S", "%T", "%U"))
    data = [int(x) for x in S.split(",") if x]
    w, H, V = parse_name(name)
    A = Avoid3(w, H, V)
    ex = A.exact_terms(max(off + len(data), 3))
    for i, x in enumerate(data):
        n = int(off) + i
        tot += 1
        if n >= 1 and ex[n] != x:
            bad.append((a, n, x, ex[n]))
    nterm += len(data)
print("entries", len(pool), "data terms", nterm, "mismatches", len(bad), bad[:10])
