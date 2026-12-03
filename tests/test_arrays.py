from discovery.arrays.avoid3 import Avoid3, parse_claim, parse_name

NAME = "Number of n X 4 0..1 arrays avoiding 0 0 0 and 0 1 1 horizontally and 0 0 1 and 1 0 1 vertically."


def test_transfer_matches_brute_and_data():
    w, H, V = parse_name(NAME)
    A = Avoid3(w, H, V)
    a = A.exact_terms(8)
    assert [a[n] for n in range(1, 9)] == [9, 81, 252, 558, 1035, 1719, 2646, 3852]  # A207020 DATA
    for n in range(2, 6):
        assert A.brute(n) == a[n]


def test_transpose():
    w, H, V = parse_name(NAME.replace("n X 4", "4 X n"))
    assert w == 4 and H[0] == (0, 0, 1) and V[0] == (0, 0, 0)


def test_certify_true_and_false():
    A = Avoid3(*parse_name(NAME))
    a = A.exact_terms(30)
    good = parse_claim("Empirical: a(n) = 6*n^3 + (27/2)*n^2 - (21/2)*n.")
    bad = parse_claim("Empirical: a(n) = 4*a(n-1) - 6*a(n-2) + 4*a(n-3) - a(n-4) + 1 for n>4.")
    b = good.gen(a, 30)
    assert all(b[n] == a[n] for n in range(1, 31))
    assert A.certify(good.q, 7, "row") and A.certify(good.q, 6, "col")
    b = bad.gen(a, 30)
    assert any(b[n] != a[n] for n in range(1, 31))
    assert not A.certify(bad.q[:3], 10, "row")


def test_gf_parse():
    cl = parse_claim("Empirical g.f.: 9*x*(1 + 5*x - 2*x^2) / (1 - x)^4. - _Colin Barker_, Jun 17 2018")
    b = cl.gen({}, 4)
    assert [b[n] for n in range(1, 5)] == [9, 81, 252, 558]
