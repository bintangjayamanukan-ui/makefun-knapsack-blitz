# makefun-knapsack-blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/bintangjayamanukan-ui/makefun-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/bintangjayamanukan-ui/makefun-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only), built for the make.fun bounty ["0/1 Knapsack Blitz: Fastest Solver Wins"](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313). It answers a whole batch of cases exactly, picking the fastest exact method per case — because the score is the least CPU time among entries that pass every hidden test.

## How it runs

The grader runs `python3 main.py` once per test. The program reads the batch from `/input/<id>.in` (the only file in `/input`) and writes one optimal value per case to `/output/<id>.out`. It never reads stdin and never writes answers to stdout.

Input format: first line `T`, then per case a line `N W`, then `N` lines of `weight value`. Output: `T` lines, one maximum total value per case, in order.

## Algorithm

For each case, let `n` be the number of usable items (weight at most `W`, value above 0) and `V` their total value. The solver picks the cheapest exact method:

1. **Everything fits** — if the usable items' total weight is at most `W`, the answer is their total value. No DP at all.
2. **Meet in the middle** — when `n ≤ 30` and both DPs below would be big: split the items in half, enumerate each half's subsets (pruned by `W`), sort the right half into a Pareto frontier, and combine with binary search.
3. **DP over capacities** — when `n × W ≤ 2,000,000`: a classic 0/1 DP, `dp[c]` = best value with weight at most `c`, updated with one list comprehension per item (`dp[w:hi+1] = [max(old, dp[c-w] + v) ...]`), with the flat tail past the reachable weight written out after each round so no stale cell is ever read again.
4. **DP over values** — when `n × V ≤ 2,000,000`: `dp[x]` = least weight of a subset worth exactly `x`, same list-comprehension update, then the largest `x` with `dp[x] ≤ W`.
5. **Pareto-frontier DP** — a fallback for any case outside the bounty's four guaranteed bounds: keep only (weight, value) pairs no other pair beats, merged item by item.

Every case in the bounty meets at least one of the four bounds, so the fallback never triggers on a valid test — it is there only so an unexpected case still gets an exact answer instead of a crash.

## Local test

```sh
python3 main.py <input.in> <output.out>
```

All four public examples in the kit match their reference outputs exactly, and the solver was checked against brute-force subset enumeration on hundreds of random small cases (plus cross-checks between methods on larger ones) and timed on stress cases shaped like each hidden test — every one runs far inside its time cap.

## License

MIT — see [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
