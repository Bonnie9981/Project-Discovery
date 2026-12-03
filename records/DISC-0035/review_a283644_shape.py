"""Reviewer check: how does a(n) of A283644 relate to a(n-8)?  Run: python records/DISC-0035/review_a283644_shape.py
Uses the simulation in results/A283644/code/check_a283644.py (N = 200)."""
import contextlib, io, os, runpy, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["x", "200"]
with contextlib.redirect_stdout(io.StringIO()):
    a = runpy.run_path(os.path.join(here, "..", "..", "results", "A283644", "code", "check_a283644.py"))["a"]
N = len(a) - 1
left = [n for n in range(16, N + 1) if str(a[n])[8:] != str(a[n - 8])]
right = [n for n in range(16, N + 1) if str(a[n])[:-8] != str(a[n - 8])]
print("claim 'a(n) = 8 new digits on the LEFT of a(n-8)' fails at", len(left), "of", N - 15, "n in 16..%d, e.g." % N, left[:8])
print("claim 'a(n) = a(n-8) followed by 8 digits on the RIGHT' fails at", right, "(n = 16..%d)" % N)
print("last 8 digits, even n >= 16:", sorted({str(a[n])[-8:] for n in range(16, N + 1, 2)}),
      " odd n >= 17:", sorted({str(a[n])[-8:] for n in range(17, N + 1, 2)}))
print("first 8 digits, even n:", sorted({str(a[n])[:8] for n in range(16, N + 1, 2)}),
      " odd n:", sorted({str(a[n])[:8] for n in range(17, N + 1, 2)}))
