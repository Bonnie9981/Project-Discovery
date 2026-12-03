"""Two-dimensional outer-totalistic cellular automata as used in Robert Price's OEIS entries (2016-2017).

The entries' Mathematica code is (5-cell von Neumann case)
    CAStep[rule_, a_] := Map[rule[[10 - #]] &, ListConvolve[{{0,2,0},{2,1,2},{0,2,0}}, a, 2], {2}]
    rule = IntegerDigits[code, 2, 10]; g = 2*stages + 1; a = single ON cell in the middle of a g x g torus
    ca = Table[ca = CAStep[rule, ca], ...]; PrependTo[ca, a]
    trim stage n (n = 0, 1, ...) to the (2n+1) x (2n+1) square around the origin.
The new value of a cell is bit number (center + 2 * #ON neighbours) of the rule code.
For the 9-cell Moore case the kernel is {{2,2,2},{2,1,2},{2,2,2}} and the rule has 18 bits.

A torus of side 2*stages+1 gives exactly the infinite-plane evolution for stages 0..stages
(information moves one cell per step), also for odd codes where the background flips.
"""
from __future__ import annotations

import numpy as np


def evolve(code: int, stages: int, moore: bool = False):
    """Return list of (2n+1)x(2n+1) uint8 arrays for n = 0..stages."""
    g = 2 * stages + 3
    nbits = 18 if moore else 10
    rule = np.array([(code >> i) & 1 for i in range(nbits)], dtype=np.uint8)
    a = np.zeros((g, g), dtype=np.uint8)
    c = g // 2
    a[c, c] = 1
    out = [a[c:c + 1, c:c + 1].copy()]
    for n in range(1, stages + 1):
        s = (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)).astype(np.int32)
        if moore:
            s += (np.roll(np.roll(a, 1, 0), 1, 1) + np.roll(np.roll(a, 1, 0), -1, 1)
                  + np.roll(np.roll(a, -1, 0), 1, 1) + np.roll(np.roll(a, -1, 0), -1, 1))
        a = rule[a + 2 * s]
        out.append(a[c - n:c + n + 1, c - n:c + n + 1].copy())
    return out


def evolve1d(code: int, stages: int):
    """Elementary CA (Wolfram code 0..255) from a single ON cell; row n trimmed to width 2n+1."""
    g = 2 * stages + 3
    a = np.zeros(g, dtype=np.uint8)
    c = g // 2
    a[c] = 1
    rule = np.array([(code >> i) & 1 for i in range(8)], dtype=np.uint8)
    out = [a[c:c + 1].copy()]
    for n in range(1, stages + 1):
        a = rule[4 * np.roll(a, 1) + 2 * a + np.roll(a, -1)]
        out.append(a[c - n:c + n + 1].copy())
    return out
