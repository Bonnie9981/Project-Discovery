from discovery.arrays.avoid3 import parse_claim
T = ["Empirical: a(n) = 2*a(n-1) + a(n-2) for n>3",
 "Empirical: a(n) = 2*a(n-1) + a(n-2) for n>3 and n<10",
 "Empirical: a(n) = 2*a(n-1) + a(n-2) for n>=3, a(n)=n for n<3",
 "Empirical: a(n) = 2*a(n-1) + a(n-2) for n>3, a(1)=5",
 "Empirical: a(n) = 3*a(n-1) - a(n-3), n>3",
 "Empirical: a(n) = 3*a(n-1) - a(n-3)",
 "Empirical: a(n) = 3*a(n-1) - a(n-3) for n=4..20",
 "Empirical: a(n) = 3*a(n-1) - a(n-3) for n>3; a(n) = n^2 for n<4",
 "Empirical: a(n) = 2*n^2 - 3*n + 1 for n>5",
 "Empirical: a(n) = a(n-1)*a(n-2)",
 "Empirical: a(n) = 4*a(n-1)^2",
 "Empirical: a(n) = 2*n*a(n-1)",
 "G.f.: x*(1+x)/(1-2*x)",
 "G.f.: x(1+x)/(1-2x)",
 "G.f.: 2*x/(2-3*x)",
 "G.f.: x*(1+x)/((1-x)^2*(1+x)) for n>3",
 "Empirical g.f.: 3 + x/(1-x)",
 "Empirical: a(n) = 2*a(n-1) - a(n-2) + 6 for n>2",
 "Empirical: a(n) = 2*a(n-1) - a(n-2) + 6*2^n",
 "Empirical: a(n) = a(n-1) + a(n-2) - n, n>2",
]
for t in T:
    c = parse_claim(t)
    print("None" if c is None else (c.kind, c.q, c.rec_from), "|", t)
