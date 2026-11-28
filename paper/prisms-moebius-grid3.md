# Counting locating-dominating sets and identifying codes in prisms, Möbius ladders and 3 × n grids

Chi Hsia, November 2026. Prepared with the help of an AI assistant (Claude). Every numerical statement was checked by independent computer programs (Section 5). The proofs are computer-assisted.

Definitions as in *Counting locating-dominating sets and identifying codes in paths and cycles* (paper/locating-dominating-paths.md). In this note, LD(G) is the number of locating-dominating sets of G and ID(G) is the number of identifying codes. Both conditions say that S meets every set of a list (Section 2 of paper/open-locating-and-ladders.md, Section 4):
- LD uses the sets N[v] for every v, and (N[u] Δ N[v]) ∪ {u, v} for every pair u, v.
- ID uses the sets N[v], and N[u] Δ N[v] for every pair u, v.

The graphs are:
- the **prism** Y_n = C_n × P_2 (n ≥ 3), with vertices (c, r), c in Z_n, r in {0, 1};
- the **Möbius ladder** M_n (n ≥ 3), which is the ladder P_2 × P_n plus the two edges (n−1, r)–(0, 1−r);
- the **grid** P_3 × P_n (n ≥ 1).

## 1. Results

Throughout, Q and P below are polynomials with integer coefficients. The full coefficient lists are in `results/prism-locating/code/gf.json` and are repeated in the OEIS drafts.

**Theorem 1 (prisms).** Sum_{n≥3} LD(Y_n) x^n = P(x)/Q(x), with
Q = 1 − 3x − x^2 − 2x^3 − 2x^4 + 14x^6 − 9x^7 − 16x^8 − x^9 − 3x^10 − 7x^11 − x^12 − x^13 − 5x^14 + 4x^15 + 2x^16 + 2x^17 − x^18 + 2x^19 + x^20 − x^21.
So LD(Y_n) = 42, 149, 523, 1742, 6156, ... (n = 3, 4, ...).
Similarly, Sum_{n≥3} ID(Y_n) x^n = P(x)/Q(x), with
Q = 1 − 3x − 3x^3 − 8x^4 + 17x^5 − 8x^6 + 7x^7 + 22x^8 − 17x^9 + 8x^10 + x^11 − 9x^12 − 10x^13 + 10x^14 − 10x^15 + 8x^16.
So ID(Y_n) = 16, 149, 413, 1416, 4805, ...

**Theorem 2 (Möbius ladders).** LD(M_n) and ID(M_n) have generating functions with the *same* denominators as in Theorem 1, and different numerators. The values are LD(M_n) = 16, 163, 513, 1768, 6170, ... and ID(M_n) = 16, 137, 413, 1400, 4805, ... (n ≥ 3).

**Theorem 3 (3 × n grids).**
- Sum_{n≥1} LD(P_3 × P_n) x^n = P/Q, where Q has degree 51: 4, 34, 229, 1566, 10627, 71989, ...
- Sum_{n≥1} ID(P_3 × P_n) x^n = P/Q, where Q has degree 47: 2, 29, 173, 1094, 7048, 45667, ...

For the grid, the recurrence was certified for n ≥ 67 (LD) and n ≥ 63 (ID). All smaller values were computed exactly.

## 2. Only nearby pairs matter

If d(u, v) ≥ 3, then N[u] and N[v] are disjoint. So (N[u] Δ N[v]) ∪ {u, v} and N[u] Δ N[v] both contain N[u]. A set S that meets N[u] therefore meets them as well. Hence only the sets N[v] and the pairs at distance ≤ 2 are needed. Each needed set lies inside the closed neighbourhoods of two vertices at distance ≤ 2, which spans at most 5 consecutive columns.

The program `discovery/newseq/transfer.py:local_masks` builds exactly this reduced list. It keeps only the inclusion-minimal sets, which does not change the condition. It was compared with the full list (all pairs) for every family in this note and every n ≤ 12.

## 3. Prisms and Möbius ladders: a trace formula

**The interior list.** Let L be the list of needed sets of a long ladder, restricted to sets lying away from both ends. These sets are translates of finitely many "templates", each placed relative to its rightmost column (`strip.py`). There are K = 5 columns per window for LD and K = 4 for ID.

**The needed sets in Y_n and M_n.** For n ≥ n_0, the needed sets of Y_n are exactly the cyclic translates of the templates. Here n_0 = 5 for LD(Y_n) and n_0 = 4 in the three other cases. For M_n the same holds, except that a set crossing the seam between columns n−1 and 0 has its row index flipped there. "Exactly" means that each list meets the same sets S, because every set of each list contains a set of the other. Two arguments establish this:
- For 4 ≤ n ≤ 30 (5 ≤ n ≤ 30 for LD(Y_n)), a program checked it (`cyclic.masks_match`).
- For larger n, every needed set comes from N[v] or from a pair at distance ≤ 2 (Section 2). Such a set depends only on the subgraph induced by the 7 columns around it, and for n ≥ 8 that subgraph is isomorphic to 7 consecutive columns of a long ladder. Inclusion-minimality is decided among sets within 9 consecutive columns, which for n ≥ 10 again look like a ladder.

**The matrix.** Let the states be the 4^(K−1) words of K−1 columns. Set T[s, s′] = 1 when the window of K columns formed by s followed by the last column of s′ meets every template anchored at its last column. Set T[s, s′] = 0 otherwise. The two cases then count as follows:
- **Prism.** A set S of Y_n is a cyclic word of n columns in which every cyclic window of K columns is good. Such words are exactly the closed walks of length n in T, so LD(Y_n), resp. ID(Y_n), equals trace(T^n) for n ≥ n_0.
- **Möbius ladder.** Let σ swap the two rows inside a column, and let R be the permutation matrix of σ on states. A set S of M_n is again a cyclic word x_0, ..., x_{n−1}, but a set crossing the seam reads the columns before the seam with rows swapped: the window ending at column c < K−1 is (σx_{n−j}, ..., σx_{n−1}, x_0, ..., x_c). A walk of length n in T from state s to state σ(s) instead checks the window (x_{n−j}, ..., x_{n−1}, σx_0, ..., σx_c), which is σ applied to the first one. The list of templates is invariant under σ (checked by the program: swapping the rows of every template gives the same list), so a window is good if and only if its image under σ is good, and the two conditions agree. Hence the count is Σ_s (T^n)[s, σ(s)] = trace(T^n R) = trace(R T^n). (The same invariance gives R T = T R, also asserted by the program, but the recurrence argument below does not need it.)

**Certification.** T is a D × D integer matrix, with D = 256 for LD and D = 64 for ID. By Cayley–Hamilton, a(n) = trace(X T^n) satisfies the recurrence given by the characteristic polynomial of T, of order D, for all n ≥ 0. A sequence that satisfies some linear recurrence of order ≤ D is determined by its first 2D terms (the program uses 2D + 2). Moreover, the Berlekamp–Massey algorithm applied to those 2D terms returns its minimal recurrence, and that recurrence holds for all n.

The program computes a(0), ..., a(2D+1) exactly:
- it works modulo primes below 2^25 with numpy, using 0 ≤ a(n) ≤ D·4^n to fix the number of primes;
- it then combines the residues with the Chinese remainder theorem.

Berlekamp–Massey on these terms gives the Q of Theorems 1 and 2. Then P is the first terms of Q·Σ a(n) x^n, after replacing a(n) by the true values for 3 ≤ n < n_0. The true values were computed by brute force (Section 5). Since the recurrence holds for n ≥ n_0 plus its order, and every earlier term is exact, P/Q holds for all n ≥ 3. ∎

*Remark.* The denominators for Y_n and M_n coincide because both counts are traces of powers of the same matrix T.

## 4. The 3 × n grid

The argument is the one in Section 4 of paper/open-locating-and-ladders.md, with columns of 3 vertices and K = 5:
- The state is the last 5 columns, so there are 2^15 states.
- V_t is the vector of numbers of partial sets after column t.
- For t ≥ t_0 = 9, V_{t+1} = M V_t for one fixed matrix M.
- The count for n columns is a fixed linear function of V_{n−7}.

The program `discovery/newseq/fast_strip.py` computes V_t modulo primes below 2^31. It checks the vector identity V_{t0+r} = Σ c_i V_{t0+r−1−i} modulo enough primes that their product exceeds 2(1 + Σ|c_i|)·8^(t0+r+1). That bound exceeds the absolute value of the left side minus the right side, so the identity holds over the integers. Applying M then gives the identity for all later t, and hence the recurrence for the counts from n = t0 + r + 7 on. This is n ≥ 67 for LD (r = 51) and n ≥ 63 for ID (r = 47).

For 1 ≤ n ≤ 24, the counts were computed by the plain column DP. That DP uses the actual needed sets of each P_3 × P_n and makes no interior assumption. The values for 15 ≤ n ≤ 184 come from the certified run. Together with the recurrence they give P/Q for all n ≥ 1. ∎

## 5. Computer checks

`results/prism-locating/code/check_batch3.py` makes the following comparisons with the generating functions:
- brute force over all subsets: Y_n and M_n for n ≤ 10, P_3 × P_n for n ≤ 6;
- for Y_n and M_n, trace(T^n) computed with plain Python integers (no primes) for n_0 ≤ n ≤ 40;
- for P_3 × P_n, the plain column DP for n ≤ 24.

With `--full`, it reruns both certificates.

The two methods were also checked against each other:
- For the 3 × n identifying codes, an earlier exploratory run of the pure-Python exact program `strip.py` (no primes) produced the same order-47 recurrence, with identical counts for 15 ≤ n ≤ 114. That run took about 62 minutes in the background, beyond the project's 600-second limit for a single check, so it is reported only as supporting evidence and is not part of the proof.
- The fast program reproduces the ladder result of the earlier note (Theorem 4 there).
