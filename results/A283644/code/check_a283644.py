"""A283644: the x-axis, from the left edge to the origin, of stage n of the 2-D 5-neighbor
outer totalistic cellular automaton "Rule 694", started from one ON cell, written as a 0/1 string.

Run:  python check_a283644.py [N]       (plain Python 3, no extra packages; N = 120 by default, about 1 second)
Rule: new value of a cell = bit number (center + 2 * number of ON von Neumann neighbours) of 694,
the same as the Mathematica program in the entry (ListConvolve with {{0,2,0},{2,1,2},{0,2,0}}).
Checks:
 1. our simulation reproduces the 20 DATA terms;
 2. Barker's conjectured a(n) = 10*a(n-1) + a(n-8) - 10*a(n-9) (n > 11) fails at every n >= 12
    already inside DATA (n = 12..19); the g.f. given with it is NOT equivalent and already fails at a(2) (111 vs 101);
 3. a(n) = a(n-2) + 10^8*a(n-8) - 10^8*a(n-10) holds for 16 <= n <= N (conjecture, checked only).
"""
import sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 120
CODE = 694
DATA = [1,11,101,1101,10101,110101,1011101,11001101,101011101,1101001101,10111011101,110011001101,
        1010111011101,11010011001101,101110111011101,1100110111001101,10101110111011101,
        110100110111001101,1011101110111011101,11001100110111001101]

R = N + 2                      # grid covers -R..R; the pattern grows by 1 cell per stage
W = 2 * R + 1
g = [[0] * W for _ in range(W)]
g[R][R] = 1
a = []
for n in range(N + 1):
    a.append(int("".join(str(g[R][R + x]) for x in range(-n, 1))))   # x = -n .. 0 on the row y = 0
    if n == N:
        break
    # outside the square |x|,|y| <= n+1 every cell has the same value as the far background;
    # 694 is even, so an all-OFF neighbourhood stays OFF and the background stays 0.
    lo, hi = R - n - 1, R + n + 1
    new = [[0] * W for _ in range(W)]
    for y in range(lo, hi + 1):
        for x in range(lo, hi + 1):
            s = g[y - 1][x] + g[y + 1][x] + g[y][x - 1] + g[y][x + 1]
            new[y][x] = (CODE >> (g[y][x] + 2 * s)) & 1
    g = new
print("1. simulation = OEIS DATA (20 terms):", a[:20] == DATA)
bad_b = [n for n in range(12, N + 1) if a[n] != 10 * a[n - 1] + a[n - 8] - 10 * a[n - 9]]
print("2. Barker's recurrence fails at n =", bad_b[:8], "... (%d of %d values n = 12..%d)" % (len(bad_b), N - 11, N))
print("   e.g. n = 12: right side =", 10 * a[11] + a[4] - 10 * a[3], "but a(12) =", a[12])
bad_c = [n for n in range(16, N + 1) if a[n] != a[n - 2] + 10**8 * a[n - 8] - 10**8 * a[n - 10]]
print("3. a(n) = a(n-2) + 10^8*a(n-8) - 10^8*a(n-10) fails at n =", bad_c, "(checked n = 16..%d)" % N)
print("   and it fails at n = 15:", a[15] != a[13] + 10**8 * a[7] - 10**8 * a[5])
