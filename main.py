"""0/1 Knapsack Blitz -- exact solver for make.fun.

Reads one batch of cases from /input/<id>.in (the only file in /input)
and writes one optimal value per case to /output/<id>.out.
Standard input is closed and standard output is not read.

For local testing: python3 main.py <input.in> <output.out>

Method picked per case (n = usable items, W = capacity):
  * every usable item fits -> answer is their total value;
  * n <= 30 and both DPs are expensive -> meet in the middle;
  * n * W small -> DP over capacities (list-comprehension updates);
  * n * total value small -> DP over values (min weight per value);
  * otherwise -> Pareto-frontier DP (correct for any input, only a
    fallback: the bounty guarantees one of the four bounds above).
Only the Python standard library is used; no network, no I/O besides
the two files above.
"""

import os
import sys
from bisect import bisect_right

INF = 10 ** 30


def dp_capacity(items, W):
    """Max value with total weight at most W, by DP over capacities.

    dp[c] is the best value of a subset of the items processed so far
    whose weight is at most c.  dp is non-decreasing in c and flat past
    cur = min(W, weight of items processed so far), because no subset
    is heavier than cur; after every round the flat tail is written
    out explicitly, so every cell always holds its true value.
    """
    dp = [0] * (W + 1)
    cur = 0
    for w, v in items:
        hi = cur + w
        if hi > W:
            hi = W
        # dp[c] = max(dp[c], dp[c - w] + v) for c in [w, hi]; the
        # right-hand slice is copied before the assignment, so the
        # update always reads the previous round's values.
        dp[w:hi + 1] = [a if a >= b + v else b + v
                        for a, b in zip(dp[w:hi + 1], dp)]
        # Past hi no subset is heavier, so dp is flat there at its new
        # value dp[hi]; materialise it, otherwise the stale tail
        # would be read as the old value (or as a source) by the next
        # round and the answer would come out too low.
        if hi < W:
            dp[hi + 1:] = [dp[hi]] * (W - hi)
        cur = hi
    return dp[W]


def dp_value(items, W, total_v):
    """Max value with total weight at most W, by DP over values.

    dp[x] is the least weight of a subset worth exactly x (INF when no
    such subset exists).  cur tracks the largest value any subset of
    the items processed so far can reach, so the update only touches
    dp[v..cur+v] and only reads dp[0..cur].
    """
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        hi = cur + v
        if hi > total_v:
            hi = total_v
        dp[v:hi + 1] = [a if a <= b + w else b + w
                        for a, b in zip(dp[v:hi + 1], dp)]
        cur = hi
    for x in range(cur, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def meet_in_middle(items, W):
    """Exact meet in the middle, for n <= 30."""
    half = len(items) // 2
    left = items[:half]
    right = items[half:]

    def subsets(part):
        subs = [(0, 0)]
        for w, v in part:
            subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
        return subs

    subs_l = subsets(left)
    subs_r = subsets(right)
    subs_r.sort()
    # Pareto frontier of the right half: weights ascending, and for
    # each weight the best value seen so far (strictly increasing).
    rw = []
    rv = []
    best = -1
    for w, v in subs_r:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for wl, vl in subs_l:
        i = bisect_right(rw, W - wl) - 1
        if i >= 0:
            cand = vl + rv[i]
            if cand > ans:
                ans = cand
    return ans


def dp_frontier(items, W):
    """Pareto-frontier DP: correct for any input, used only as a
    fallback when a case meets none of the bounty's four bounds.

    The frontier holds (weight, -value) pairs, weights ascending and
    values strictly increasing, so no pair is beaten on both axes.
    """
    ws = [0]
    nvs = [0]  # negated values
    for w, v in items:
        j = bisect_right(ws, W - w)
        if j == 0:
            continue
        nws = [x + w for x in ws[:j]]
        nnvs = [x - v for x in nvs[:j]]
        pairs = list(zip(ws + nws, nvs + nnvs))
        pairs.sort()  # by weight, then by -value: larger value first
        kept_w = []
        kept_nv = []
        low = None  # smallest -value (largest value) seen so far
        for pw, pnv in pairs:
            if low is None or pnv < low:
                low = pnv
                kept_w.append(pw)
                kept_nv.append(pnv)
        ws = kept_w
        nvs = kept_nv
    return -nvs[-1]


def solve_case(items, W):
    """Optimal 0/1 knapsack value for one case."""
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(usable)
    cap_cost = n * W
    val_cost = n * total_v
    # Meet in the middle beats both DPs once the cheaper DP is big.
    if n <= 30 and min(cap_cost, val_cost) > 30000:
        return meet_in_middle(usable, W)
    if cap_cost <= val_cost and cap_cost <= 2000000:
        return dp_capacity(usable, W)
    if val_cost <= 2000000:
        return dp_value(usable, W, total_v)
    if n <= 30:
        return meet_in_middle(usable, W)
    return dp_frontier(usable, W)


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        names = sorted(f for f in os.listdir('/input')
                       if f.endswith('.in'))
        stem = names[0][:-3]
        in_path = os.path.join('/input', names[0])
        os.makedirs('/output', exist_ok=True)
        out_path = os.path.join('/output', stem + '.out')
    with open(in_path, 'rb') as f:
        nums = list(map(int, f.read().split()))
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        seg = nums[pos:pos + 2 * n]
        pos += 2 * n
        items = list(zip(seg[0::2], seg[1::2]))
        answers.append(str(solve_case(items, W)))
    with open(out_path, 'w') as f:
        f.write('\n'.join(answers))
        f.write('\n')


if __name__ == '__main__':
    main(sys.argv)
