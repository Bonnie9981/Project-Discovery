"""A265382: total number of ON cells in rows 0..n of the "Rule 158" elementary cellular automaton.

Run:  python check_a265382.py          (plain Python 3, no extra packages)
Checks:
 1. our simulation reproduces the 52 terms of the OEIS DATA;
 2. the row shapes: row 0 = "1"; row 2m+1 = "111" + "0011"*m; row 2m (m >= 1) = "111" + "0111"*(m-1) + "01"
    (for every row up to N, and the one-step proof: applying the rule to each shape gives the next shape);
 3. Barker's closed form and g.f. agree with the simulation;
 4. the printed recurrence a(n) = 2a(n-1) - 2a(n-2) - a(n-3) + a(n-4) fails, while
    a(n) = a(n-1) + 2a(n-2) - 2a(n-3) - a(n-4) + a(n-5) (from the g.f. denominator) holds.
"""
N = 1000
DATA = [1,4,8,13,20,27,37,46,59,70,86,99,118,133,155,172,197,216,244,265,296,319,353,378,415,442,
        482,511,554,585,631,664,713,748,800,837,892,931,989,1030,1091,1134,1198,1243,1310,1357,1427,
        1476,1549,1600,1676,1729]
RULE = 158


def step(row):
    """One step of an elementary CA; row is a 0/1 string, outside cells are 0; result is 2 cells longer."""
    p = "00" + row + "00"
    return "".join(str((RULE >> int(p[i - 1:i + 2], 2)) & 1) for i in range(1, len(p) - 1))


def shape(n):
    if n == 0:
        return "1"
    m = n // 2
    return "111" + "0011" * m if n % 2 else "111" + "0111" * (m - 1) + "01"


rows = ["1"]
for n in range(1, N + 1):
    rows.append(step(rows[-1]))
ok_shape = all(rows[n] == shape(n) for n in range(N + 1))
# the proof step: the rule maps shape(n) to shape(n+1) for small n, and the periodic middle part
# is handled by the same local windows for every m (see the proof page), so these cases cover all n.
ok_step = all(step(shape(n)) == shape(n + 1) for n in range(0, 12))
total, a = 0, []
for r in rows:
    total += r.count("1")
    a.append(total)
print("1. simulation = OEIS DATA (52 terms):", a[:len(DATA)] == DATA)
print("2. row shapes hold for n <= %d:" % N, ok_shape, "; one-step check n = 0..11:", ok_step)
closed = all(16 * a[n] == 10 * n * n + 2 * (-1) ** n * n + 34 * n - 3 * (-1) ** n + 19 for n in range(N + 1))
# g.f. (1+3x+2x^2-x^3)/((1-x)^3(1+x)^2): denominator 1 - x - 2x^2 + 2x^3 + x^4 - x^5
num = [1, 3, 2, -1]
den = [1, -1, -2, 2, 1, -1]
g = []
for n in range(N + 1):
    v = (num[n] if n < len(num) else 0) - sum(den[i] * g[n - i] for i in range(1, min(n, 5) + 1))
    g.append(v)
print("3. closed form OK:", closed, "; g.f. OK:", g == a)
bad_printed = [n for n in range(5, N + 1) if a[n] != 2 * a[n - 1] - 2 * a[n - 2] - a[n - 3] + a[n - 4]]
bad_correct = [n for n in range(5, N + 1) if a[n] != a[n - 1] + 2 * a[n - 2] - 2 * a[n - 3] - a[n - 4] + a[n - 5]]
print("4. printed recurrence fails at n =", bad_printed[:6], "... (%d of %d values n = 5..%d)" % (len(bad_printed), N - 4, N))
print("   e.g. n = 5:", "2*20 - 2*13 - 8 + 4 =", 2 * 20 - 2 * 13 - 8 + 4, "but a(5) =", a[5])
print("   corrected recurrence fails at n =", bad_correct)
