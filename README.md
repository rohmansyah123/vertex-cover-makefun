# vertex-cover-makefun
[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rohmansyah123/vertex-cover-makefun/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rohmansyah123/vertex-cover-makefun/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

## Entered on make.fun

Fast exact minimum vertex cover solver for the make.fun bounty
"Minimum Vertex Cover: Fast Exact Graph Kernel".

`main.py` (Python 3.13, standard library only) reads one batch from
`/input/<id>.in` and writes one answer per graph to `/output/<id>.out`:
the size of a minimum vertex cover of each graph (up to 64 graphs of up
to 40 vertices, repeated edges counting once).

A minimum vertex cover is the complement of a maximum independent set.
Each connected component is solved apart: sparse components by a
bitmask branch-and-bound that always takes degree-0/1 vertices into the
independent set and otherwise branches on a maximum-degree vertex
(memoised on the remaining-vertex mask), and dense or near-regular
components by a Tomita-style maximum-clique search on the complement
graph, bounded by a greedy colouring of the complement.

## Run

Place a case file at `/input/<id>.in`, then run:

```
python3 main.py
```

Answers appear at `/output/<id>.out`, one line per graph in input order.
