"""p12_stats (22 Dec 2026): the tests that P12 registers. Standard library only, Python 3.12 or later.

Q1  exact conditional test of a common odds ratio below 1: P7's H5 code (verifier_ceiling_phase01.ipynb, cell 10).
Q2  certified-wrong rate at matched coverage: the solver against a plain vote of the same four models, both checking the
    same generators' answers. consensus_gap (S4) is the same comparison with no generator.
Q3  does the share of label errors among certified-wrong answers rise with generator accuracy? A trend score with the
    problem as the unit; p from shuffling the L/M labels among problems within each dataset.
S2  best of N under selection pressure, in expectation over the order of the saved samples.
S5  exact within-problem trend: do hits on one kind of problem rise (or fall) with generator accuracy?
_self_test() checks each one against a closed form, a brute-force count or a hand calculation.
"""
import itertools
import math
import random
from collections import Counter, defaultdict
from fractions import Fraction as F

VERSION = "p12_stats 2026-12-22"
ALPHA = 1 / 60          # each of the three primary questions: 0.05 split three ways


# ---------------------------------------------------------------------------------------- Q1 (P7's H5 test)
def hyper_pmf_table(N, K, n):
    lo, hi = max(0, n - (N - K)), min(n, K)
    tot = math.comb(N, n)
    return {a: F(math.comb(K, a) * math.comb(N - K, n - a), tot) for a in range(lo, hi + 1)}


def exact_common_or(tables, side="lower"):
    """One-sided exact conditional test of H0: common odds ratio = 1.
    tables: one (a, b, c, d) per dataset = agree on F_3, veto on F_3, agree off F_3, veto off F_3 (inside C_3).
    side 'lower' tests OR < 1 (R below r_0), 'upper' OR > 1. Returns (p, T, E[T] under H0), T = sum of a."""
    dist, t_obs = {0: F(1)}, 0
    for a, b, c, d in tables:
        pmf = hyper_pmf_table(a + b + c + d, a + c, a + b)
        new = defaultdict(F)
        for s, ps in dist.items():
            for x, px in pmf.items():
                new[s + x] += ps * px
        dist = dict(new)
        t_obs += a
    keep = (lambda s: s <= t_obs) if side == "lower" else (lambda s: s >= t_obs)
    return float(sum(v for s, v in dist.items() if keep(s))), t_obs, float(sum(s * v for s, v in dist.items()))


def rates(tables):
    """R, r_0, a_F, a_G and lambda from the pooled counts."""
    a, b, c, d = (sum(t[i] for t in tables) for i in range(4))
    aF, aG = a / (a + b), c / (c + d)
    return {"R": a / (a + c) if a + c else None, "r0": (a + b) / (a + b + c + d),
            "a_F": aF, "a_G": aG, "lambda": aF / aG if aG else None}


def holm(pvalues, alpha=ALPHA):
    """pvalues: {name: p}. Returns the set of names rejected by Holm's step-down at level alpha."""
    out, m = set(), len(pvalues)
    for i, (name, p) in enumerate(sorted(pvalues.items(), key=lambda kv: kv[1])):
        if p >= alpha / (m - i):
            break
        out.add(name)
    return out


# ---------------------------------------------------------------------------------------- Q2 (matched coverage)
def support(x, votes, same):
    """How many of the direct answers in votes match x (None = no answer). same(a, b): the scorer's match."""
    return 0 if x is None else sum(1 for y in votes if y is not None and (x == y or same(x, y) or same(y, x)))


def vote_item(votes, same, is_wrong):
    """The four models' own consensus on a problem: its level is the largest support among their direct answers.
    Returns (level, share of the best-supported answers that are wrong)."""
    got = [a for a in votes if a is not None]
    if not got:
        return 0, F(0)
    sup = [support(x, got, same) for x in got]
    top = max(sup)
    best = [x for x, s in zip(got, sup) if s == top]
    return top, F(sum(1 for x in best if is_wrong(x)), len(best))


def cum_counts(cells):
    """cells: {(level, wrong share): count}. Returns {k: (accepted, wrong)} for level >= k, k = 1..max."""
    top = max((lv for lv, _ in cells), default=0)
    out, A, W = {}, 0, 0.0
    for k in range(top, 0, -1):
        for (lv, w), n in cells.items():
            if lv == k:
                A += n
                W += float(w) * n
        out[k] = (A, W)
    return out


def wrong_at(cum, a):
    """Expected wrong answers among the a best-supported problems, ties broken at random. None if a is out of reach."""
    pa, pw = 0, 0.0
    if a == 0:
        return 0.0
    for k in sorted(cum, reverse=True):
        A, W = cum[k]
        if a <= A:
            return pw + (W - pw) * ((a - pa) / (A - pa) if A > pa else 0.0)
        pa, pw = A, W
    return None


def q2_gap(strata):
    """strata: one {type: count} per dataset; a problem's type is one (certified 0/1, wrong 0/1, support 0-4) per
    generator, for that generator's answer. For each generator and dataset the vote accepts as many answers as the
    solver certifies, best supported first. Returns (vote's certified-wrong rate - solver's), pooled over generators
    and datasets: total wrong over total accepted. Positive: the solver is lower."""
    acc = ws = wv = 0.0
    for t in strata:
        for g in range(len(next(iter(t)))):
            cells, A, W = Counter(), 0, 0
            for key, n in t.items():
                cert, wrong, sup = key[g]
                cells[(sup, wrong)] += n
                if cert:
                    A += n
                    W += wrong * n
            x = wrong_at(cum_counts(cells), A)
            if x is None:
                return None
            acc, ws, wv = acc + A, ws + W, wv + x
    return (wv - ws) / acc if acc else None


def consensus_gap(strata, k=3):
    """S4, no generator. strata: one {(solver level, solver wrong 0/1, vote level, vote wrong share): count} per dataset.
    In each dataset the vote accepts as many problems as the solver does at >= k votes.
    Returns (vote error - solver error), pooled: total wrong over total accepted. Positive: the solver is lower."""
    acc = ws = wv = 0.0
    for t in strata:
        vote = Counter()
        A = W = 0
        for (ls, w_s, lv, w_v), n in t.items():
            vote[(lv, w_v)] += n
            if ls >= k:
                A += n
                W += w_s * n
        x = wrong_at(cum_counts(vote), A)
        if x is None:
            return None
        acc, ws, wv = acc + A, ws + W, wv + x
    return (wv - ws) / acc if acc else None


def _multinomial(rng, n, probs):
    out, left, rest = [], n, 1.0
    for p in probs[:-1]:
        x = 0 if left == 0 or rest <= 0 else rng.binomialvariate(left, min(1.0, max(0.0, p / rest)))
        out.append(x)
        left -= x
        rest -= p
    out.append(left)
    return out


def bootstrap(strata, stat, B=10000, seed=1234):
    """Resample problems within each dataset (a multinomial draw over problem types). Sorted statistics."""
    rng = random.Random(seed)
    prep = []
    for t in strata:
        keys = sorted(t, key=repr)
        n = sum(t.values())
        prep.append((keys, n, [t[key] / n for key in keys]))
    vals = [stat([dict(zip(keys, _multinomial(rng, n, pr))) for keys, n, pr in prep]) for _ in range(B)]
    return sorted(v for v in vals if v is not None)


def interval(vals, alpha=ALPHA):
    """Two-sided percentile interval at level 1 - alpha from sorted bootstrap statistics (nearest rank)."""
    r = max(1, math.ceil(alpha / 2 * len(vals)))
    return vals[r - 1], vals[len(vals) - r]


# ---------------------------------------------------------------------------------------- Q3 and S5 (trends with accuracy)
def midranks2(values):
    """Twice the midranks (integers), so that ties stay exact."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    out, i = [0] * len(values), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for q in range(i, j + 1):
            out[order[q]] = i + j + 2          # 2 x the mean of ranks i+1 .. j+1
        i = j + 1
    return out


def trend_exact(hits, accuracies, direction):
    """hits: one 0/1 tuple per problem, a column per generator; accuracies: one number per generator.
    Given how many generators hit a problem, H0 makes every set of that size equally likely.
    T = sum of 2 x rank(accuracy) over hits. direction 'rise': p = P(T >= t); 'fall': p = P(T <= t).
    Problems hit by none or by all carry no information. Returns (p, t, E[T], informative problems)."""
    s = midranks2(accuracies)
    G, dist, t_obs, used, cache = len(s), {0: F(1)}, 0, 0, {}
    for h in hits:
        m = sum(h)
        if m in (0, G):
            continue
        used += 1
        t_obs += sum(x for x, y in zip(s, h) if y)
        if m not in cache:
            tot = math.comb(G, m)
            cache[m] = {t: F(v, tot) for t, v in Counter(sum(c) for c in itertools.combinations(s, m)).items()}
        new = defaultdict(F)
        for a, pa in dist.items():
            for b, pb in cache[m].items():
                new[a + b] += pa * pb
        dist = dict(new)
    if not used:
        return 1.0, 0, 0.0, 0
    p = sum(v for t, v in dist.items() if (t >= t_obs if direction == "rise" else t <= t_obs))
    return float(p), t_obs, float(sum(t * v for t, v in dist.items())), used


def share_trend(strata, accuracies, B=100000, seed=1234):
    """strata: one list per dataset of (y, hits): y = 1 for a label error (L), 0 for a misformalization (M);
    hits = a 0/1 tuple, one per generator. Every hit is one certified-wrong answer.
    In dataset d: s_d = the hit-weighted mean accuracy rank, pi_d = the share of hits on L problems. A problem adds
    U = (y - pi_d) * sum over its hits of (rank - s_d); Z = sum U / sqrt(sum U^2) over all datasets: the logistic
    score for a trend in P(L | certified wrong), one intercept per dataset, over its problem-clustered standard error.
    p = (1 + shuffles with Z* >= Z) / (B + 1), labels shuffled among problems within each dataset.
    For the opposite direction, pass the accuracies negated.
    Returns {"Z", "p", "shares": label-error share per generator, "wrong": certified-wrong answers per generator}."""
    r = [x / 2 for x in midranks2(accuracies)]
    data = []
    for rows in strata:
        n = [sum(h) for _, h in rows]
        N = sum(n)
        if not N:
            continue
        S = [sum(x for x, y in zip(r, h) if y) for _, h in rows]
        mean = sum(S) / N
        data.append(([y for y, _ in rows], n, N, [a - k * mean for a, k in zip(S, n)]))

    def z(labels):
        num = den = 0.0
        for y, (_, n, N, u) in zip(labels, data):
            pi = sum(k for k, t in zip(n, y) if t) / N
            for t, v in zip(y, u):
                x = (t - pi) * v
                num += x
                den += x * x
        return num / math.sqrt(den) if den > 0 else 0.0

    labels = [list(d[0]) for d in data]
    z0, rng, ge = z(labels), random.Random(seed), 0
    for _ in range(B):
        for y in labels:
            rng.shuffle(y)
        ge += z(labels) >= z0 - 1e-12
    wrong = [sum(h[g] for rows in strata for _, h in rows) for g in range(len(r))]
    lab = [sum(h[g] for rows in strata for y, h in rows if y) for g in range(len(r))]
    return {"Z": z0, "p": (1 + ge) / (B + 1), "wrong": wrong, "shares": [a / b if b else None for a, b in zip(lab, wrong)]}


# ---------------------------------------------------------------------------------------- S2 (best of N)
def p_any(m, N, K=8):
    """P(a random size-N subset of K samples holds at least one of the m that match)."""
    return 1 - F(math.comb(K - m, N), math.comb(K, N))


def best_of(strata, N, K=8):
    """strata: one {(in F_3, m): count} per dataset, m = samples whose answer is the consensus value.
    Returns expected (accepted, wrong, R) when the first certified of N random samples is accepted."""
    A = W = 0.0
    for t in strata:
        for (f, m), n in t.items():
            x = float(p_any(m, N, K)) * n
            A += x
            W += x * f
    return A, W, (W / A if A else None)


# ---------------------------------------------------------------------------------------- checks
def _self_test():
    # Q1: one table is Fisher's exact test (Fisher's tea table, one-sided 17/70 either way)
    p, t, e = exact_common_or([(1, 3, 3, 1)])
    assert abs(p - 17 / 70) < 1e-15 and t == 1 and e == 2.0
    assert abs(exact_common_or([(3, 1, 1, 3)], "upper")[0] - 17 / 70) < 1e-15
    assert holm({"a": .001, "b": .02, "c": .03}, .05) == {"a", "b", "c"} and holm({"a": .02, "b": .03}, .05) == {"a", "b"}
    assert holm({"a": .03, "b": .04}, .05) == set() and holm({"a": .01, "b": .06}, .05) == {"a"}
    # Q2: grouping under a tolerance, then interpolation by hand
    near = lambda x, y: abs(x - y) <= 1e-6 * abs(y)
    assert vote_item([5, 5.000001, 7, None], near, lambda v: v == 7) == (2, 0)
    assert vote_item([1, 1, 2, 2], near, lambda v: v == 1) == (2, F(1, 2)) and vote_item([None] * 4, near, None) == (0, 0)
    assert vote_item([3, 3, 3, 3], near, lambda v: True) == (4, 1) and vote_item([1, 2, 3, 4], near, lambda v: v > 1) == (1, F(3, 4))
    cum = cum_counts({(4, F(1)): 1, (4, F(0)): 9, (3, F(1)): 5, (3, F(0)): 5})
    assert cum[4] == (10, 1.0) and cum[3] == (20, 6.0)
    assert wrong_at(cum, 10) == 1.0 and abs(wrong_at(cum, 15) - 3.5) < 1e-12 and wrong_at(cum, 21) is None
    assert support(5, [5, 5.000001, 7, None], near) == 2 and support(None, [1, 1], near) == 0
    # one generator: the solver certifies 9 with 1 wrong; the vote's 10 best-supported hold 1 wrong, so 0.9 among 9
    one = {((1, 0, 4),): 6, ((1, 1, 4),): 1, ((1, 0, 2),): 2, ((0, 0, 4),): 3, ((0, 1, 3),): 2, ((0, 0, 0),): 5}
    assert abs(q2_gap([one]) - (0.9 - 1) / 9) < 1e-12
    # a second generator certified on 5 with 0 wrong, whose 5 best-supported hold 2 wrong
    two = {((1, 0, 4), (1, 0, 3)): 5, ((1, 0, 4), (0, 1, 4)): 1, ((1, 1, 4), (0, 1, 4)): 1, ((1, 0, 2), (0, 0, 1)): 2,
           ((0, 0, 4), (0, 0, 0)): 3, ((0, 1, 3), (0, 0, 0)): 2, ((0, 0, 0), (0, 0, 0)): 5}
    assert abs(q2_gap([two]) - (0.9 - 1 + 2 - 0) / 14) < 1e-12
    # no generator: the solver accepts 15 with 3 wrong; the vote's 15 best hold 3.5 wrong in expectation: gap = 0.5 / 15
    tab = {(3, 1, 4, F(1)): 1, (3, 1, 3, F(0)): 2, (4, 0, 4, F(0)): 9, (3, 0, 3, F(1)): 3, (0, 0, 3, F(1)): 2, (0, 0, 3, F(0)): 3,
           (0, 0, 1, F(1)): 5}
    assert abs(consensus_gap([tab]) - 0.5 / 15) < 1e-12 and abs(consensus_gap([tab, tab]) - 0.5 / 15) < 1e-12
    v = bootstrap([tab], consensus_gap, B=400, seed=1)
    lo, hi = interval(v, 0.05)
    assert lo < 0.5 / 15 < hi and (lo, hi) == (v[9], v[390])
    # S5 with two generators is the exact sign test
    for up, down in ((6, 0), (10, 2), (15, 5)):
        hits = [(0, 1)] * up + [(1, 0)] * down + [(1, 1)] * 4 + [(0, 0)] * 3
        want = sum(math.comb(up + down, i) for i in range(up, up + down + 1)) / 2 ** (up + down)
        got = trend_exact(hits, [0.5, 0.9], "rise")
        assert abs(got[0] - want) < 1e-15 and got[3] == up + down
        assert abs(trend_exact(hits, [0.9, 0.5], "fall")[0] - want) < 1e-15
    # S5 with four generators against brute force
    rng = random.Random(7)
    hits = [tuple(int(rng.random() < 0.5) for _ in range(4)) for _ in range(5)]
    acc = [0.4, 0.6, 0.6, 0.9]
    s = midranks2(acc)
    assert s == [2, 5, 5, 8]
    t = sum(x for h in hits if 0 < sum(h) < 4 for x, y in zip(s, h) if y)
    allT = [sum(sum(c) for c in pick) for pick in
            itertools.product(*[list(itertools.combinations(s, sum(h))) for h in hits if 0 < sum(h) < 4])]
    assert abs(trend_exact(hits, acc, "rise")[0] - sum(x >= t for x in allT) / len(allT)) < 1e-12
    # Q3 on a small table: Z by hand from the definition, p against every labelling
    acc = [0.3, 0.6, 0.9]
    rows = [(1, (0, 1, 1)), (1, (0, 0, 1)), (0, (1, 1, 0)), (0, (1, 0, 0)), (0, (0, 1, 1)), (1, (1, 1, 1)), (0, (0, 0, 0))]
    n, sc = [sum(h) for _, h in rows], [sum(k + 1 for k, y in enumerate(h) if y) for _, h in rows]
    mean = sum(sc) / sum(n)

    def z_def(y):
        pi = sum(k for k, t in zip(n, y) if t) / sum(n)
        U = [(t - pi) * (a - k * mean) for t, a, k in zip(y, sc, n)]
        return sum(U) / math.sqrt(sum(u * u for u in U))
    got = share_trend([rows], acc, B=20000, seed=3)
    assert abs(got["Z"] - z_def([y for y, _ in rows])) < 1e-12
    allz = [z_def([int(i in c) for i in range(7)]) for c in itertools.combinations(range(7), 3)]
    want = sum(v >= got["Z"] - 1e-12 for v in allz) / len(allz)
    assert abs(got["p"] - want) < 0.015 and got["wrong"] == [3, 4, 4] and got["shares"] == [1 / 3, 2 / 4, 3 / 4]
    # S2 against brute force over all subsets
    for m in range(9):
        for N in range(1, 9):
            want = F(sum(1 for c in itertools.combinations(range(8), N) if any(i < m for i in c)), math.comb(8, N))
            assert p_any(m, N) == want
    assert best_of([{(1, 8): 2, (0, 4): 4, (0, 0): 5}], 1) == (4.0, 2.0, 0.5)
    return True


if __name__ == "__main__":
    print(VERSION, "self-test", _self_test())
