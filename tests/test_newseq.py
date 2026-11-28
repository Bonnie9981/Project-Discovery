"""DISC-0027: new-sequence generator, transfer-matrix counter and the path/cycle check script."""
import importlib.util
from pathlib import Path

from discovery.newseq import graphsets as G, transfer as T

ROOT = Path(__file__).resolve().parent.parent


def _check_paths():
    p = ROOT / "results/locating-dominating-path/code/check_paths.py"
    spec = importlib.util.spec_from_file_location("check_paths", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_bruteforce_matches_transfer():
    for fam, W, ns in (("path", 5, range(1, 11)), ("cycle", 5, range(10, 13))):
        for prop in ("dominating", "identifying_code", "locating_dominating", "open_locating"):
            for n in ns:
                g = G.FAMILIES[fam](n)
                S, P = G.properties(g)
                pc = G.popcount(S)
                ok = P[prop]
                cnt = int(ok.sum())
                exp = (cnt, int(pc[ok].min()), int((pc[ok] == pc[ok].min()).sum())) if cnt else (0, 0, 0)
                assert T.stats(g, prop, W) == exp, (fam, prop, n)


def test_known_counts():
    # dominating sets of P_n: A000213-shifted 1, 3, 5, 9, 17, 31, 57
    assert [T.stats(G.path(n), "dominating", 5)[0] for n in range(1, 8)] == [1, 3, 5, 9, 17, 31, 57]


def test_berlekamp_massey_fibonacci():
    assert [int(c) for c in T.berlekamp_massey([1, 1, 2, 3, 5, 8, 13, 21])] == [1, 1]


def test_check_paths_small():
    m = _check_paths()
    from itertools import product
    for n in range(1, 11):
        words = list(product((0, 1), repeat=n))
        assert m.brute(m.path, m.is_ld, n) == sum(map(m.ld_word_path, words)) == m.LD_PATH[n - 1]
        assert m.brute(m.path, m.is_id, n) == sum(map(m.id_word_path, words)) == m.ID_PATH[n - 1]
        if n >= 3:
            assert (m.brute(m.cycle, m.is_ld, n) == m.A001642[n - 1]) == (n != 4)


def test_old_formulas_small():
    p = ROOT / "results/open-locating-cycle/code/check_old.py"
    spec = importlib.util.spec_from_file_location("check_old", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for n in range(1, 13):
        assert m.brute(m.path, n) == m.old_path(n)
        if n >= 3:
            assert m.brute(m.cycle, n) == m.old_cycle(n)


def test_strip_matches_window_dp():
    from discovery.newseq import strip as ST
    for prop in ("locating_dominating", "identifying_code"):
        S = ST.Strip("ladder", prop)
        for n in range(S.lo + S.hi + S.K, 13):
            assert S.count(n) == T.stats(ST.ladder(n), prop, S.nb)[0]


def _batch3():
    p = ROOT / "results/prism-locating/code/check_batch3.py"
    spec = importlib.util.spec_from_file_location("check_batch3", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_local_masks_equal_full_list():
    from discovery.newseq import cyclic as CY
    from discovery.newseq import strip as ST
    for f in (ST.ladder, ST.grid3, CY.prism, CY.moebius):
        for prop in ("locating_dominating", "identifying_code", "open_locating"):
            for n in range(3, 9):
                a, b = T.masks_for(f(n), prop), T.local_masks(f(n), prop)
                assert (a is None) == (b is None) and (a is None or set(a) == set(b))


def test_cyclic_id_certificate_and_brute():
    from discovery.newseq import cyclic as CY
    m = _batch3()
    for fam, f, tw in (("prism", CY.prism, False), ("moebius", CY.moebius, True)):
        coef = CY.certify("identifying_code", tw)[0]
        Q = [1] + [-c for c in coef]
        while Q[-1] == 0:
            Q.pop()
        g = m.GF[f"{fam}_identifying_code"]
        assert Q == g["Q"]
        a = m.series(g["P"], g["Q"], 9)
        assert [m.brute(f(n), "identifying_code") for n in range(3, 9)] == a[3:9]


def test_fast_strip_reproduces_ladder_and_grid3():
    from discovery.newseq import fast_strip as FS
    coef, nfrom, _, _ = FS.certify("ladder", "identifying_code", nterms=60)
    assert coef == [2, 2, 6, 10, -4, -1, -6, -8, -2, 8] and nfrom == 24
    m = _batch3()
    for prop in ("locating_dominating", "identifying_code"):
        g = m.GF[f"grid3_{prop}"]
        a = m.series(g["P"], g["Q"], 10)
        d = FS.direct_counts("grid3", prop, range(1, 10))
        assert [d[n] for n in range(1, 10)] == a[1:10]
