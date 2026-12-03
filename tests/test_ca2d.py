"""ca2d: the cellular-automaton simulator used in DISC-0035 reproduces OEIS DATA."""
from discovery.arrays.ca2d import evolve, evolve1d


def test_rule158_rows_and_totals():
    E = evolve1d(158, 30)
    tot, a = 0, []
    for e in E:
        tot += int(e.sum())
        a.append(tot)
    assert a[:12] == [1, 4, 8, 13, 20, 27, 37, 46, 59, 70, 86, 99]  # A265382
    for n in range(1, 31):
        m = n // 2
        want = "111" + "0011" * m if n % 2 else "111" + "0111" * (m - 1) + "01"
        assert "".join(map(str, E[n])) == want


def test_rule694_x_axis():
    E = evolve(694, 19)
    a = [int("".join(map(str, E[n][n][:n + 1]))) for n in range(20)]
    assert a[:8] == [1, 11, 101, 1101, 10101, 110101, 1011101, 11001101]  # A283644
    assert a[19] == 11001100110111001101
