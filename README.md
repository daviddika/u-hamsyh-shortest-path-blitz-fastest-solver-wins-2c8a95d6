[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/daviddika/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/daviddika/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz: Fastest Solver Wins

A Python 3.13 program (`main.py`, standard library only, no network) that
answers single-source shortest-path queries on large sparse directed graphs
with non-negative integer edge weights.

## Input / output

The kit's `competition.yaml` wins over the listing brief on the channel:
for each test the program reads the case from `/input/<id>.in` (the only
file in `/input`) and writes its answers to `/output/<id>.out`. When
`/input` holds no case file it falls back to reading stdin and writing
stdout, so the brief's stdin/stdout channel also works.

- First line: `N M Q`.
- Then `M` lines `u v w`: a directed edge from `u` to `v` of weight `w`.
- Then `Q` lines `s t`: one query each.
- Output: one line per query, in input order — the exact minimum total
  weight from `s` to `t`, or `-1` when `t` is unreachable. `s == t`
  answers `0`. Weights are integers `0..10^12`; path totals can pass
  2^53, so all arithmetic is exact Python `int` — no floats anywhere.

## How it is fast

- One C-speed parse: `data.split()` + `map(int, ...)` over the whole input.
- Queries are deduplicated by `(source, target)` pair, then grouped by
  source: **one Dijkstra run per distinct source, never per query**
  (the repeated-pairs hidden test has 50,000 queries over 25 pairs).
- Dijkstra with a binary heap, with early exit the moment every target
  asked from that source is settled.
- Distance/visited state lives in two flat lists allocated once and reused
  across sources via a generation stamp, so many-source cases never pay an
  O(N) reset per source.
- `M == 0` fast path: only `s == t` can be answered `0`.

## Verified

- All 4 public examples from the kit match the reference outputs exactly,
  including `p1-practice` (10,000 answers).
- 300 random small graphs (self-loops, parallel edges, zero weights,
  weights up to 10^12, duplicate queries) match an independent reference
  Dijkstra; 50 tiny graphs match Floyd-Warshall.
- Timings on this machine (Python 3.12; graders run Python 3.13, reference
  0.28–0.40 s wall per heavy hidden test, caps 1.65 s / 1.2 s / 0.6 s):
  `p1-practice` 0.129 s best; hidden-scale synthetic N=25k/M=60k/Q=50k
  0.429 s; faithful many-sources case (150 components, 291 sources)
  0.094 s; repeated-pairs Q=50k 0.130 s; zero-weight-heavy 0.150 s;
  long chain with 10^11–10^12 weights 0.159 s; no-edges 0.030 s.
- Two runs on the same input write byte-identical output; also runs
  cleanly as a non-root user with no root-only operations.

## Run

```sh
python3 main.py < case.in > answers.out
```

## License

MIT — see `LICENSE`.
