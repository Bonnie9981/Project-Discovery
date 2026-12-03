"""Critic: independent brute force (no discovery.* import). Reads name from sqlite, enumerates R x C arrays as NAMED
(rows R, columns C; horizontal = along a row left->right, vertical = along a column top->bottom)."""
import glob, json, random, re, sqlite3, sys
import numpy as np
db = sqlite3.connect(glob.glob("data/oeis/index/*.sqlite")[0])
NM = re.compile(r"Number of (n|\d+) X (n|\d+) 0\.\.1 arrays avoiding (\d \d \d) and (\d \d \d) horizontally and (\d \d \d) and (\d \d \d) vertically")
def count(R, C, H, V):
    N = R * C
    g = np.arange(1 << N, dtype=np.int64)
    cell = lambda i, j: (g >> (i * C + j)) & 1
    ok = np.ones(1 << N, bool)
    for i in range(R):
        for j in range(C - 2):
            t = [cell(i, j + s) for s in range(3)]
            for p in H: ok &= ~((t[0] == p[0]) & (t[1] == p[1]) & (t[2] == p[2]))
    for j in range(C):
        for i in range(R - 2):
            t = [cell(i + s, j) for s in range(3)]
            for p in V: ok &= ~((t[0] == p[0]) & (t[1] == p[1]) & (t[2] == p[2]))
    return int(ok.sum())
def data_of(a):
    # DATA is NOT in the sqlite `line` table (only seq.nterms); read the raw oeisdata file.
    txt = open(f"data/oeis/oeisdata/seq/{a[:4]}/{a}.seq").read()
    S = "".join(l.split(None, 2)[2].strip() for l in txt.splitlines() if l[:2] in ("%S", "%T", "%U"))
    off = int(str(db.execute("select offset from seq where anum=?", (a,)).fetchone()[0]).split(",")[0])
    return off, [int(x) for x in S.split(",") if x]
def test(a, maxcells=22):
    name = db.execute("select name from seq where anum=?", (a,)).fetchone()[0]
    m = NM.match(name); r, c, *ps = m.groups()
    H = [tuple(map(int, s.split())) for s in ps[:2]]; V = [tuple(map(int, s.split())) for s in ps[2:]]
    off, data = data_of(a); res = []
    for n in range(max(off, 1), 40):
        R, C = (n if r == "n" else int(r)), (n if c == "n" else int(c))
        if R * C > maxcells or n - off >= len(data): break
        res.append((n, count(R, C, H, V), data[n - off]))
    return a, r, c, res
if __name__ == "__main__":
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    pool = []
    for f in ["check_w2-5", "check_w6-7"]:
        pool += [e["anum"] for e in json.load(open(f"records/DISC-0034/{f}.json"))]
    pick = random.sample(pool, 24)
    # force some k X n ones
    kxn = [a for a in pool if re.search(r"Number of \d+ X n", db.execute("select name from seq where anum=?", (a,)).fetchone()[0])]
    pick = list(dict.fromkeys(pick + random.sample(kxn, min(6, len(kxn)))))
    print("pool", len(pool), "kXn entries", len(kxn))
    bad = 0
    for a in pick:
        a, r, c, res = test(a)
        mis = [x for x in res if x[1] != x[2]]
        bad += bool(mis)
        print(a, f"{r}X{c}", "terms", [x[0] for x in res], "MISMATCH" if mis else "ok", mis[:2], flush=True)
    print("entries", len(pick), "with mismatch", bad)
