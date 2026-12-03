"""A269637: number of length-n words over {0..5} in which each repeated value (a letter equal to the
letter before it) differs from the previous repeated value by +2 or -1.

Run:  python check_a269637.py          (plain Python 3, no extra packages)
Checks:
 1. our count (transfer over states (last letter, last repeated value)) reproduces the 20 DATA terms;
 2. the printed order-10 recurrence fails (first at n = 11);
 3. the order-13 recurrence (the printed one plus 583350*a(n-11) + 364874*a(n-12) + 80630*a(n-13))
    holds for n = 14..N.  Proof for all n: there are only 6*7 = 42 states, so the residual
    r(n) = a(n) - sum c_i a(n-i) is itself a linear recurrent sequence of order <= 42 (it is u*M^(n-14)*w);
    a linear recurrent sequence of order <= 42 that is 0 at 42 consecutive places is 0 forever.
    We check far more than 42 places.
"""
from collections import defaultdict

N = 400
K = 5
DATA = [6,36,210,1209,6876,38738,216528,1202353,6639294,36486190,199677806,1088813760,5918190122,
        32077034918,173421804818,935474530883,5035906367464,27059901888584,145161762258568,777537033208493]
PRINTED = [29, -330, 1730, -2815, -9981, 36088, 31192, -161403, -158561, 291970]
FULL = PRINTED + [583350, 364874, 80630]

state = defaultdict(int)  # (last letter, last repeated value or None) -> number of words
for v in range(K + 1):
    state[(v, None)] += 1
a = {1: sum(state.values())}
for n in range(2, N + 1):
    new = defaultdict(int)
    for (last, rep), c in state.items():
        for v in range(K + 1):
            if v == last:  # v is a repeated value
                if rep is not None and v - rep not in (2, -1):
                    continue
                new[(v, v)] += c
            else:
                new[(v, rep)] += c
    state = new
    a[n] = sum(state.values())
print("number of states:", len(state), "(at most 6*7 = 42)")
print("1. count = OEIS DATA (20 terms):", [a[n] for n in range(1, 21)] == DATA)


def bad(c, lo):
    return [n for n in range(lo, N + 1) if a[n] != sum(ci * a[n - 1 - i] for i, ci in enumerate(c))]


b10 = bad(PRINTED, 11)
print("2. printed recurrence fails at n =", b10[:5], "... (%d of %d values n = 11..%d)" % (len(b10), N - 10, N))
n = 11
print("   e.g. n = 11: printed right side =", sum(ci * a[n - 1 - i] for i, ci in enumerate(PRINTED)), "but a(11) =", a[11])
b13 = bad(FULL, 14)
print("3. order-13 recurrence fails at n =", b13, "(checked n = 14..%d, %d consecutive values > 42)" % (N, N - 13))
